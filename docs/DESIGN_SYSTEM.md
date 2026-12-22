# Design System — Tamil Nadu Police Cyber Crime Wing (P3)

Principle: authoritative, calm, high-contrast operations console built for 8-hour shift legibility across **mobile phones (375px+), tablets (768px+), and desktops (1024px–1440px+)**. WCAG AA/AAA contrast, keyboard-first, `prefers-reduced-motion` honoured.

## Tamil Nadu Police Official Color Palette (Tailwind v4 CSS variables)
| Token | Hex | Role |
|---|---|---|
| `--tnp-navy` | `#0B1F3A` | Official Police Dress Navy — command header, mobile bottom bar, primary CTA, browser `theme-color` |
| `--tnp-crimson` | `#9B1C1C` | Official TN Police Crest Crimson — Kill Switch, Stop, Revoke, Danger/Error, mobile alert badges ONLY |
| `--tnp-brass` | `#B47B1A` / `#D4A23C` | Uniform Brass / Khaki Gold — 3px top authority strip, shield emblem, active mobile tab highlight |
| `--tnp-khaki-tint` | `#F6F5F0` | Warm parchment-khaki operational canvas |
| `--tnp-surface` | `#FFFFFF` | Crisp ledger cards and data tables |
| `--tnp-border` | `#DDD9CE` | Khaki-slate hairline dividers |
| `--tnp-ink` / `--tnp-ink-muted` | `#111827` / `#4B5563` | High-contrast body (>15:1) and secondary (>7:1) ink |
| `--tnp-ok` / `--tnp-warn` / `--tnp-info` | `#166534` / `#854D0E` / `#1E40AF` | Semantic status only (always paired with dot + explicit text label) |

## Responsive Multi-Device Architecture
| Viewport | Navigation | Conversations | Connector Matrix | Touch Targets |
|---|---|---|---|---|
| **Mobile (`< 768px`)** | Fixed bottom Command Navy icon bar (`Home`, `Cases`, `Chats`, `Links`, `Profiles`, `Audit`) + safe-area padding (`env(safe-area-inset-bottom)`) | 3-tab mobile sub-switcher (`List` / `Chat` / `Controls`) + back arrow | Stacked cards (zero horizontal scroll) | `>= 40–44px` height on all controls |
| **Tablet (`768px–1023px`)** | Horizontal top tab bar | Mobile sub-switcher until `lg` | Full table | Standard |
| **Desktop (`>= 1024px`)** | Horizontal top tab bar + full bilingual header | Simultaneous 3-panel workspace | Full table | Keyboard + mouse |

## Typography & Accessibility
- Primary UI: `Atkinson Hyperlegible`, `Inter`, `Noto Sans Tamil` (15 px base, 1.5 line-height).
- Data/Hashes/IDs: `JetBrains Mono` with `tabular-nums`.
- Native HTML `<dialog>` (`showModal()`) confirmation with mandatory audit reason for Kill Switch, Stop Engagement, and Revoke.
- Skip link, `aria-live="polite"`, explicit `<label htmlFor>`, `aria-hidden="true"` on decorative icons, `:focus-visible` outlines, URL state sync (`?tab=&conv=`), role-locked Admin tabs.
