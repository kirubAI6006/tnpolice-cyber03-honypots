# Test Strategy

| Type | Coverage | Tools |
|---|---|---|
| Unit | Guard rules, normalisation, extraction, state transitions | pytest, hypothesis |
| Connector contract | status, receive, send, history, capability, errors | pytest contract suite |
| Integration | Telegram + WhatsApp test accounts | pytest, sandbox creds |
| Browser | Two authorised mock e-commerce sites | Playwright Test |
| Agent | Adaptive conversation, contradiction, unexpected info | Scenario harness |
| Security | RBAC, secrets, webhook validation, SSRF, prompt injection | pytest, scanners |
| Evidence | Hash, manifest, verify, tamper | pytest |
| Performance | Concurrency, latency, queue | Locust/k6 |
| Resilience | Retry, duplicate webhook, outage, takeover race | Fault injection |
| UAT | IO workflows, report usefulness | Manual |
| Red team | Scope escape, malicious input, unsafe output | Manual + scripted |

Gate: sprint closes only with acceptance rows green ([report](../TEST_AND_ACCEPTANCE_REPORT.md)) and actual output logged.
