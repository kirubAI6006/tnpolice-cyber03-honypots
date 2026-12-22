"""Cross-platform indicator correlation (EXACT / WEAK / SEMANTIC).
Never auto-merges accounts or identities; creates PENDING candidates for human decision.
"""
import math
from uuid import uuid4
from sqlalchemy.orm import Session
from app.db import CorrelationRow, ExtractedIndicatorRow


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def _char_ngrams(s: str, n: int = 3) -> dict[str, int]:
    s = f" {s.lower()} "
    out: dict[str, int] = {}
    for i in range(max(1, len(s) - n + 1)):
        g = s[i:i + n]
        out[g] = out.get(g, 0) + 1
    return out


def cosine_sim(a: str, b: str) -> float:
    va, vb = _char_ngrams(a), _char_ngrams(b)
    dot = sum(va[k] * vb.get(k, 0) for k in va)
    na = math.sqrt(sum(v * v for v in va.values()))
    nb = math.sqrt(sum(v * v for v in vb.values()))
    return round(dot / (na * nb), 4) if na and nb else 0.0


# Type-specific fuzzy rules: never apply one fuzzy threshold across all types
_FUZZY_ALLOWED = {"EMAIL", "UPI", "HANDLE", "ALIAS", "URL"}


def run_correlation_for_indicator(
    db: Session,
    ind: ExtractedIndicatorRow,
    semantic_threshold: float = 0.85,
) -> list[CorrelationRow]:
    others = (
        db.query(ExtractedIndicatorRow)
        .filter(
            ExtractedIndicatorRow.indicator_type == ind.indicator_type,
            ExtractedIndicatorRow.conversation_id != ind.conversation_id,
        )
        .all()
    )
    created: list[CorrelationRow] = []
    for other in others:
        pair_exists = db.query(CorrelationRow).filter(
            ((CorrelationRow.ind_a_id == ind.id) & (CorrelationRow.ind_b_id == other.id))
            | ((CorrelationRow.ind_a_id == other.id) & (CorrelationRow.ind_b_id == ind.id))
        ).first()
        if pair_exists:
            continue

        match_type: str | None = None
        score = 0.0
        explanation = ""

        if ind.norm_value == other.norm_value:
            match_type = "EXACT"
            score = 1.0
            explanation = (
                f"Exact normalised {ind.indicator_type} match ({ind.norm_value}) across conversations. "
                "Shared indicator only — not proof of same person."
            )
        elif ind.indicator_type in _FUZZY_ALLOWED:
            dist = levenshtein(ind.norm_value, other.norm_value)
            if 0 < dist <= 2 and min(len(ind.norm_value), len(other.norm_value)) >= 5:
                match_type = "WEAK"
                score = round(1.0 - dist / max(len(ind.norm_value), len(other.norm_value)), 3)
                explanation = (
                    f"Weak fuzzy {ind.indicator_type} similarity (edit distance {dist}): "
                    f"'{ind.norm_value}' vs '{other.norm_value}'. Requires investigator review."
                )
            else:
                sim = cosine_sim(ind.norm_value, other.norm_value)
                if sim >= semantic_threshold:
                    match_type = "SEMANTIC"
                    score = sim
                    explanation = (
                        f"Semantic/n-gram similarity ({sim:.2f}) between "
                        f"'{ind.norm_value}' and '{other.norm_value}'. Requires investigator review."
                    )

        if match_type:
            row = CorrelationRow(
                id=f"cor-{uuid4().hex[:10]}",
                ind_a_id=ind.id,
                ind_b_id=other.id,
                match_type=match_type,
                score=score,
                explanation=explanation,
                state="PENDING",
            )
            db.add(row)
            created.append(row)

    db.flush()
    return created


def build_correlation_graph(db: Session, case_ids: list[str]) -> dict:
    """Build node/edge graph for React Flow / Cytoscape. Never emits a SAME_PERSON edge."""
    if not case_ids:
        return {"nodes": [], "edges": []}
    inds = db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.case_id.in_(case_ids)).all()
    ind_map = {i.id: i for i in inds}
    nodes: dict[str, dict] = {}
    edges: list[dict] = []

    for i in inds:
        conv_node = f"conv:{i.conversation_id}"
        if conv_node not in nodes:
            nodes[conv_node] = {"id": conv_node, "type": "CONVERSATION", "label": i.conversation_id, "case_id": i.case_id}
        ind_node = f"ind:{i.id}"
        nodes[ind_node] = {
            "id": ind_node,
            "type": i.indicator_type,
            "label": i.norm_value,
            "classification": i.classification,
            "case_id": i.case_id,
            "message_id": i.message_id,
        }
        edges.append({
            "id": f"e-dis-{i.id}",
            "source": conv_node,
            "target": ind_node,
            "relation": "DISCLOSED_IN",
        })

    cors = db.query(CorrelationRow).all()
    for c in cors:
        if c.ind_a_id in ind_map and c.ind_b_id in ind_map:
            rel = "SAME_IDENTIFIER" if c.match_type == "EXACT" else "POSSIBLE_SIMILARITY"
            if c.state == "ACCEPTED":
                rel = "REVIEWED_AND_ACCEPTED"
            edges.append({
                "id": f"e-cor-{c.id}",
                "source": f"ind:{c.ind_a_id}",
                "target": f"ind:{c.ind_b_id}",
                "relation": rel,
                "match_type": c.match_type,
                "score": c.score,
                "state": c.state,
            })

    return {"nodes": list(nodes.values()), "edges": edges}
