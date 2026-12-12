# Public Research & Media Architecture

Status: approved concept
Last updated: 2026-12-13

## Purpose

One research system, two products, several distinct public interfaces. Platforms are not independent editorial teams and content is not copied everywhere by default.

Products:
- Research models and tools.
- Education: teaching the methods, reasoning and practical use of research tools.

The author's research method and intellectual position connect the products. The book is the long-form authorial layer; it is not a sales funnel.

## Single architecture

```mermaid
flowchart TB
    R["Research system<br/>data · methods · experiments · decisions"]
    P1["Product A<br/>Research models & tools"]
    P2["Product B<br/>Education"]
    M["Author method<br/>reasoning · uncertainty · reflection"]

    R --> P1
    R --> P2
    R --> M

    R --> G["GitHub<br/>code · data contracts · methods · reproducibility"]
    R --> V["VC.ru<br/>research checkpoints"]
    R --> H["Habr<br/>completed end-to-end research"]
    R --> S["Smart-Lab<br/>monthly · quarterly · annual portfolio snapshots<br/>and changes in trading logic"]
    R --> T["Pulse<br/>Twitter-like short-form trading log only"]

    M --> L["LitRes: Books in Progress<br/>serial nonfiction book · author voice"]
    P1 --> W["Own website<br/>central public hub"]
    P2 --> W
    G --> W
    V --> W
    H --> W
    S --> W
    T --> W
    L --> W
    M --> W

    W --> WD["Public dashboard<br/>delayed, disclosure-controlled portfolio data"]
    W --> WR["Research map<br/>status · stages · outputs · limitations"]
    W --> WC["Contacts & product entry points"]

    classDef dark fill:#111111,color:#FFFFFF,stroke:#777777,stroke-width:1px;
    classDef mid fill:#292929,color:#FFFFFF,stroke:#999999,stroke-width:1px;
    classDef light fill:#E5E5E5,color:#111111,stroke:#777777,stroke-width:1px;
    class R,P1,P2,M dark;
    class G,V,H,S,T,L mid;
    class W,WD,WR,WC light;
```

## Platform contracts

| Platform | Exclusive role | Content boundary |
|---|---|---|
| Pulse | Short-form trading log, Twitter-like | Trading decisions, position changes, market observations, and quant material only when it directly affects trading. No general research diary. |
| VC.ru | Research checkpoints | Completed stages with a standalone result: task, method, observations, interpretation, limits, next stage. Current first checkpoint: EDA. |
| Habr | Finished research | End-to-end work from dataset and specification through analysis, validation, implementation and tool. Not intermediate checkpoints. Target reading time 20–40 minutes, without padding. |
| Smart-Lab | Portfolio reporting | Monthly, quarterly and annual portfolio snapshots; changes in trading logic. First publication only after the global macro layer and complete toolchain are formed. No obligation to engage in comments. |
| LitRes | Authorial book | Philosophy, views, psychology, reflection and the author's method. Serial publication through Books in Progress. Not a course funnel or a repackaged trading feed. |
| Own website | Main public hub; highest infrastructure priority | Contacts, product entry points, portfolio dashboard, research map, publication index. Dashboard disclosure must be delayed and explicitly scoped. |
| GitHub | Technical source of truth | Code, data contracts, methods, reproducible outputs, experiment history and limitations. Not a media channel or a mirror of every internal note. |

## Publication routing

- One source event may produce one or more outputs, but each output must have a platform-specific reason.
- A trading event routes to Pulse. It does not automatically become a VC article.
- A completed research checkpoint routes to VC. It does not qualify for Habr until the research is complete and reproducible.
- A finished end-to-end research result may route to Habr and be indexed on the website.
- Portfolio reporting routes to Smart-Lab on the defined reporting cadence.
- Authorial reflection routes to the book only when it advances the book's central thesis.
- GitHub records the technical evidence behind public claims. Public content must not overstate what the committed evidence supports.
- The website is the canonical public navigation layer; it links to platform-native publications rather than duplicating their full content.

## Editorial and visual rules

- All diagrams: black, white and grayscale only. Any other hue is prohibited.
- Diagram style: strict Mermaid-like flowcharts; no decorative illustration, gradients, shadows, ornamental cards or visual effects.
- Minimum visual complexity; maximum logical clarity.
- Technical terms may remain in the research vocabulary, but every public technical section must provide a concise interpretation.
- No forced daily publishing quota. Publish when a real trading event or research result exists.
- No fabricated performance, implied execution, causal claim or model validation.
- Public portfolio dashboard uses delayed data and a defined disclosure policy. Internal positions, operational monitoring and private model diagnostics do not become public by default.

## Product positioning

Two products remain distinct:
1. Research models and tools: demonstrate the ability to build and validate research infrastructure.
2. Education: teach the reasoning, methodology and practical use of those tools.

The authorial layer explains the intellectual method connecting them. It must not collapse either product into generic financial-influencer positioning.

## Open editorial gate

Before the LitRes book starts serial publication, freeze:
- one-sentence central thesis;
- intended reader and reader transformation;
- chapter-level structure;
- publication cadence compatible with research workload;
- separation between book material, technical research articles and product promotion.

The book is not to be started as an unstructured stream of daily notes.
