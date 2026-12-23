# Architecture decisions

One file per decision: what was decided, why, and what it costs. A decision is changed by a new record that names the
one it replaces, not by editing the old one. `docs/SANYI.md` lists what must not change; these records say why some of
it is the way it is. Decisions about the wiki's content live in the wiki, in their domain directory.

| Record | Decision |
|---|---|
| [0001](0001-lab-code-runs-in-a-container.md) | Lab code can run in a container that holds no host secret |
| [0002](0002-registry-is-the-one-tool-validator.md) | The tool registry is the one validator on every surface |
| [0003](0003-typed-tool-results.md) | Tools return a typed result; a miss is not evidence |
| [0004](0004-ranking-is-steps-over-modules.md) | Ranking is one ordered list of steps over small modules |
| [0005](0005-index-builds-are-artifacts.md) | An index build is an immutable artifact with a manifest |
