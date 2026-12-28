# Explore the curriculum plan

**Anyone can start at any depth.** These 63 proposals span [ten subject families](../content/example/taxonomy.json).
Browse them below by 28 topic groups. The [structured inventory](../content/inventory.json)
connects each proposal to a durable cluster and one or more of 47 subdomains.
The same subject can appear in more than one family. This is an initial plan
for learners across educational levels. It will change as gaps are identified.

[Browse subjects](#browse-the-planned-subjects) · [Inspect the drafts](#examples-and-evidence) · [Update coverage](#how-to-update-coverage)

For current counts, run `python3 -m knowledge coverage` or add `--locale pt-BR`.
The [coverage rules](coverage.md) separate each language, depth and representation.
A question, proposed link, machine draft or fallback is never proof of a complete
lesson, subject or translation. No example has human approval or publication clearance.

## How to read and extend the map

- **Start anywhere.** Each row gives **introductory · intermediate · advanced** questions or concepts, then a **practical** choice. These are independent entry points. Offer plain language, spoken explanations with transcripts, examples, optional math, tactile or visual descriptions, keyboard access and a printable text route. Make all published content free without an account, payment, quiz, earlier lesson, age band or credential. Private opt-in history never changes coverage or access. [WCAG 2.2](https://www.w3.org/TR/WCAG22/).
- **Languages.** English opens first in development. Honor explicit choices. In a preview or exceptional legacy gap, identify each fallback visibly and audibly. Require [every published lesson](integration.md#published-lesson-checks), including all depths, navigation, formats and activities, in every official language. Commission Brazilian originals and independent review by fluent Brazilian Portuguese speakers. European Portuguese and machine drafts cannot stand in for `pt-BR`. Authors can start in any language. All Portuguese labels and reasons below are unreviewed proposals.
- **Keys.** Family IDs come from the catalog. A short key such as `ma01` identifies a topic group and `ma01-b` a proposal here. Preserve these anchors across renames. Match each to the `proposal` field on the corresponding cluster. They do not create new concept records. One cluster may serve multiple domains.
- **Connections.** The first link in each row proposes an **association / relação** unless marked **application / aplicação**, from a concept to a project. Extra links take you back to related topics. *Uses / Usa* points back along an application without reversing its meaning. Use identical targets in the network and accessible list. No link implies causality or required study.
- **Priority.** *Pilot* connects plants, music and creative technology. *Core* broadens the starter map. *Expand* identifies further gaps. This order guides authoring only.

## Examples and evidence

Use these [example records](../content/example/records.json) to trace a small part of
five clusters through their [evidence links](../content/example/links.json). The
[rights ledger](../content/example/rights.json) marks original material as
`pending` and bibliographic pointers as `citation-only`. The
[translation ledger](../content/example/translations.json) records machine drafts.
The Portuguese original in the germination row has no English body. The English
inspection view labels that fallback without adding English coverage.

| Cluster | Example | Exact draft records | Claim and source IDs |
| --- | --- | --- | --- |
| [ma01-b · Intervals](#ma01-b) | Intermediate reasoning and practical text/table | `concept:time-interval`, `skill:bound-an-event`, `learning-object:two-notes`, `learning-object:two-checks` | `claim:interval` → `source:nist`. Examples also use `claim:leaf-stages` |
| [ma02-a · Roots in algebra](#ma02-a) | Introductory algebra example | `concept:polynomial-root`, `question:which-root` | `claim:polynomial-zero` → `source:utah-roots`. The question also uses `claim:root-functions` |
| [pl01-a · Germination](#pl01-a) | Introductory comparison, optional path and Portuguese activity | `question:first-leaves`, `concept:imbibition`, `concept:seed-swelling`, `concept:cotyledon`, `concept:true-leaf`, `pathway:looking-for-leaves`, `learning-object:seedling-stages` | `claim:seedling-milestones` → `source:embrapa-hortalicas`, `claim:water-swelling` → `source:missouri`, `claim:seed-leaves` → `source:seed-anatomy` and `source:penn-state`, `claim:leaf-stages` → `source:wisconsin`. Also uses `claim:interval` |
| [pl01-b · Plant roots](#pl01-b) | Introductory root functions | `concept:plant-root` | `claim:root-functions` → `source:oregon` |
| [ar01-a · Leaf story](#ar01-a) | Practical prompt only | `project:leaf-story` | `claim:interval`, `claim:leaf-stages` as above |

## Browse the planned subjects

[Maths and reasoning](#math-reasoning) · [Physical and Earth sciences](#physical-science) · [Theoretical sciences](#theoretical-science) · [Life sciences](#life-science) · [Botany and gardening](#plants) · [Medicine and health](#medicine-health) · [Technology and engineering](#technology-engineering) · [Arts and creative production](#arts-media) · [Music and sound](#music) · [People, cultures and everyday skills](#people)

<a name="math-reasoning"></a>

### Maths and reasoning / Matemática e raciocínio

`math-reasoning` · `ma01` Quantities and measurement · `ma02` Algebra and geometry · `ma03` Change and proof · `ma04` Statistics and data

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="ma01-a"></a>**ma01-a** Number sense / Noção de número | counting · fractions and ratios · precision | Compare two scaled diagrams | [te04-a · Scale a plan / Ajuste a escala do desenho](#te04-a)<br>*Also / Veja também* [Use of lab equipment / Uso de equipamentos de laboratório](#te05-a) · [Music theory / Teoria musical](#mu01-a) · [Economics and everyday numeracy / Economia e matemática do dia a dia](#pe05-c) | Core |
| <a name="ma01-b"></a>**ma01-b** Time intervals / Intervalos de tempo | before and after · interval bounds · uncertainty | Compare fictional notebook and table entries | *Application / Aplicação* [ar01-a · Show the unknown interval / Mostre o intervalo incerto](#ar01-a)<br>*Also / Veja também* [Acoustics and string vibration / Acústica e vibração de cordas](#ph01-b) · [Germination and leaves / Germinação e folhas](#pl01-a) | Pilot |
| <a name="ma02-a"></a>**ma02-a** Equations and roots / Equações e raízes | unknowns and zeros · polynomial roots · multiplicity | Test values on a graph or in text | [pl01-b · Contrast two roots / Compare dois sentidos de raiz](#pl01-b) | Core |
| <a name="ma02-b"></a>**ma02-b** Geometry and linear algebra / Geometria e álgebra linear | shape · coordinates and vectors · transformations | Rotate a drawing or coordinate list | [ar01-b · Move a scene / Mova uma cena](#ar01-b)<br>*Also / Veja também* [Metalworking / Trabalho com metais](#te04-b) | Core |
| <a name="ma03-a"></a>**ma03-a** Calculus / Cálculo | change · derivatives and integrals · differential models | Describe slopes on a growth plot | [ls02-b · Compare growth models / Compare modelos de crescimento](#ls02-b)<br>*Also / Veja também* [Animation and film / Animação e cinema](#ar01-b) | Expand |
| <a name="ma03-b"></a>**ma03-b** Logic and proof / Lógica e demonstrações | if and then · counterexamples · induction | Find a flaw in a proof | [te02-a · Trace a condition / Verifique uma condição](#te02-a)<br>*Also / Veja também* [Software engineering / Engenharia de software](#te02-b) | Core |
| <a name="ma04-a"></a>**ma04-a** Probability and statistics / Probabilidade e estatística | chance · sampling · inference under bias | Compare two fictional samples | [ls02-a · Compare inherited traits / Compare características herdadas](#ls02-a)<br>*Also / Veja também* [Evaluating models / Como avaliar modelos](#ts01-a) · [Health literacy and public health / Informação em saúde e saúde pública](#mh01-b) · [Psychology / Psicologia](#pe01-a) | Core |
| <a name="ma04-b"></a>**ma04-b** Data interpretation and visualization / Interpretação e visualização de dados | axes · distributions · uncertainty and distortion | Redraw a chart and explain it in text | [pe04-a · Find misleading scales / Identifique escalas enganosas](#pe04-a)<br>*Also / Veja também* [Quantum theory / Teoria quântica](#ts01-c) · [Scientific imaging / Imagens científicas](#te05-b) | Pilot |

Math educators check worked examples, counterexamples and units. A statistician checks sampling and inference. Document dataset permission, origin and transformations. Supply table and text equivalents for charts. [Math standards](https://www.thecorestandards.org/Math/), [MIT calculus](https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/), [ASA GAISE](https://www.amstat.org/education/guidelines-for-assessment-and-instruction-in-statistics-education-%28gaise%29-reports), [W3C complex images](https://www.w3.org/WAI/tutorials/images/complex/).

<a name="physical-science"></a>

### Physical and Earth sciences / Ciências físicas e da Terra

`physical-science` · `ph01` Physics · `ph02` Chemistry and materials · `ph03` Earth, ocean and space

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="ph01-a"></a>**ph01-a** Motion and gravity / Movimento e gravidade | position · forces and orbits · numerical error | Predict a fictional spacecraft path | *Application / Aplicação* [te03-a · Test a trajectory / Teste uma trajetória](#te03-a)<br>*Also / Veja também* [Relativity / Relatividade](#ts01-b) | Pilot |
| <a name="ph01-b"></a>**ph01-b** Acoustics and string vibration / Acústica e vibração de cordas | vibration · frequency and period · resonance | Compare fictional waveforms in plots or text | [ma01-b · Time one cycle / Meça a duração de um ciclo](#ma01-b)<br>*Also / Veja também* [Sensing and signals / Sensores e sinais](#te01-b) · [Instrument timbre / Timbre dos instrumentos](#mu01-b) | Pilot |
| <a name="ph01-c"></a>**ph01-c** Electricity and magnetism / Eletricidade e magnetismo | charge · fields · induction | Explain a guitar pickup from a diagram | [te01-b · Trace the signal / Acompanhe o sinal](#te01-b)<br>*Also / Veja também* [Electronics design / Projeto de circuitos eletrônicos](#te01-a) | Pilot |
| <a name="ph01-d"></a>**ph01-d** Light and optics / Luz e óptica | shadows · refraction · resolution limits | Match rays to an image description | [te05-b · Explain image detail / Explique os detalhes da imagem](#te05-b)<br>*Also / Veja também* [Gardening / Horta e jardinagem](#pl02-a) | Core |
| <a name="ph01-e"></a>**ph01-e** Heat and energy / Calor e energia | temperature · transfer · thermodynamics | Read a cooling curve | [ph03-b · Compare heat transport / Compare o transporte de calor](#ph03-b) | Core |
| <a name="ph02-a"></a>**ph02-a** Chemistry and materials / Química e materiais | matter · bonding · structure and properties | Sort fictional material cards | [te04-b · Compare material choices / Compare materiais](#te04-b)<br>*Also / Veja também* [Woodworking / Marcenaria](#te04-a) | Core |
| <a name="ph03-a"></a>**ph03-a** Geology and climate / Geologia e clima | rocks and weather · cycles · climate attribution | Annotate a map or short time series | [ls02-b · Connect climate and habitat / Relacione clima e habitat](#ls02-b) | Core |
| <a name="ph03-b"></a>**ph03-b** Oceanography / Oceanografia | tides · currents and salinity · coupled ocean systems | Interpret a fictional temperature profile | [ls02-b · Compare marine habitats / Compare habitats marinhos](#ls02-b)<br>*Also / Veja também* [Heat and energy / Calor e energia](#ph01-e) · [Microbiology / Microbiologia](#ls01-b) | Core |
| <a name="ph03-c"></a>**ph03-c** Astronomy / Astronomia | sky motions · stars · observational limits | Describe a simulated light curve | [ts01-b · Test models of gravity / Teste modelos de gravidade](#ts01-b) | Expand |

Physics, chemistry and Earth science specialists check model limits, units and measurement methods. Verify map and image rights. Source real observations separately from simulations. [National Academies physical science](https://www.nationalacademies.org/read/13165/chapter/9), [Earth and space](https://www.nationalacademies.org/read/13165/chapter/11), [NOAA oceanography](https://oceanservice.noaa.gov/facts/oceanographer.html), [Maryland string physics](https://lecdem.physics.umd.edu/tools-and-resources/lecdem-blog/486-demonstration-highlight-guitar-oscilloscope-blog.html).

<a name="theoretical-science"></a>

### Theoretical sciences / Ciências teóricas

`theoretical-science` · `ts01` Models and theoretical physics

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="ts01-a"></a>**ts01-a** Evaluating models / Como avaliar modelos | model vs observation · prediction · falsifiability and limits | Compare two explanations against one table | [ma04-a · Test a prediction / Teste uma previsão](#ma04-a)<br>*Also / Veja também* [Schools of thought / Correntes de pensamento](#pe03-d) | Core |
| <a name="ts01-b"></a>**ts01-b** Relativity / Relatividade | reference frames · spacetime · observational tests | Contrast two model predictions | [ph01-a · Compare gravity models / Compare modelos de gravidade](#ph01-a)<br>*Also / Veja também* [Astronomy / Astronomia](#ph03-c) | Expand |
| <a name="ts01-c"></a>**ts01-c** Quantum theory / Teoria quântica | discrete outcomes · superposition · measurement and interpretation | Read simulated probability charts | [ma04-b · Compare distributions / Compare distribuições](#ma04-b) | Expand |

A theorist and a measurement specialist distinguish observation, derivation, tested range, interpretation and speculation. Check assumptions and rights for any reused plots. [Scientific practices](https://www.nationalacademies.org/read/13165/chapter/7), [NASA relativity](https://science.nasa.gov/astrophysics/programs/physics-of-the-cosmos/general-relativity-and-the-nature-of-spacetime/), [NIST quantum concepts](https://www.nist.gov/blogs/taking-measure/5-concepts-can-help-you-understand-quantum-mechanics-and-technology-without).

<a name="life-science"></a>

### Life sciences / Ciências da vida

`life-science` · `ls01` Cells and organisms · `ls02` Inheritance and living systems

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="ls01-a"></a>**ls01-a** Biology and cells / Biologia e células | living things · cell structures · regulation | Label an original diagram or explain it orally | [te05-b · Relate scale to visibility / Relacione escala e visibilidade](#te05-b)<br>*Also / Veja também* [Roots and plant physiology / Raízes e fisiologia vegetal](#pl01-b) · [Human physiology / Fisiologia humana](#mh01-a) | Core |
| <a name="ls01-b"></a>**ls01-b** Microbiology / Microbiologia | microbial diversity · ecological roles · limits of classification | Compare illustrated habitats or descriptions | [ph03-b · Relate microbes to oceans / Relacione microrganismos e oceanos](#ph03-b) | Core |
| <a name="ls01-c"></a>**ls01-c** Evolution and diversity / Evolução e diversidade | variation · selection · ancestry and uncertainty | Compare two possible family trees of species | [ls02-a · Connect variation and inheritance / Relacione variação e herança](#ls02-a) | Core |
| <a name="ls02-a"></a>**ls02-a** Genetics and development / Genética e desenvolvimento | traits · inheritance · gene–environment interactions | Reason from fictional plant traits | [pl01-a · Separate mass from timing / Diferencie massa e tempo de desenvolvimento](#pl01-a)<br>*Also / Veja também* [Probability and statistics / Probabilidade e estatística](#ma04-a) · [Evolution and diversity / Evolução e diversidade](#ls01-c) | Pilot |
| <a name="ls02-b"></a>**ls02-b** Ecology / Ecologia | habitats · food webs · population dynamics | Explain a change in a fictional food web | [pl02-a · Map a garden habitat / Mapeie o habitat de uma horta](#pl02-a)<br>*Also / Veja também* [Calculus / Cálculo](#ma03-a) · [Geology and climate / Geologia e clima](#ph03-a) · [Oceanography / Oceanografia](#ph03-b) | Core |

Biologists check organism, population and limits of inference. Use fictional family histories and original diagrams. Keep microbiology conceptual, using no cultures or protocols. Separate clinical claims for medical review. [National Academies life science](https://www.nationalacademies.org/read/13165/chapter/10), [NHGRI genetics](https://www.genome.gov/genetics-glossary/Genetics), [ASM curriculum scope](https://asm.org/guideline/asm-curriculum-guidelines-for-undergraduate-microb).

<a name="plants"></a>

### Botany and gardening / Botânica e jardinagem

`plants` · `pl01` Plant biology · `pl02` Horticulture

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="pl01-a"></a>**pl01-a** Germination and leaves / Germinação e folhas | seed swelling · cotyledons and true leaves · timing vs biomass | Compare fictional day 4 and day 6 notes | [ma01-b · Bound the time of leaf emergence / Delimite quando a folha surgiu](#ma01-b)<br>*Also / Veja também* [Genetics and development / Genética e desenvolvimento](#ls02-a) | Pilot |
| <a name="pl01-b"></a>**pl01-b** Roots and plant physiology / Raízes e fisiologia vegetal | roots · transport and leaves · resource allocation | Explain a labeled drawing in words | [ls01-a · Connect cells to organs / Relacione células e órgãos](#ls01-a)<br>*Also / Veja também* [Equations and roots / Equações e raízes](#ma02-a) | Core |
| <a name="pl02-a"></a>**pl02-a** Gardening / Horta e jardinagem | site and season · soil and water · local tradeoffs | Sketch a garden or plan it in text | [ph01-d · Map the shade / Mapeie a sombra](#ph01-d)<br>*Also / Veja também* [Ecology / Ecologia](#ls02-b) | Core |

A botanist checks species, stage definitions and exceptions. A local horticulturist checks season and regional suitability. Use original illustrations and clearly fictional measurements. [Wisconsin Fast Plants](https://fastplants.org/grow-fast-plants-2/), [Ceará botany, p. 1](https://www.ced.seduc.ce.gov.br/wp-content/uploads/sites/82/2021/04/Morfologia-Raiz.pdf), [Minas Gerais small gardens](https://www.agenciaminas.mg.gov.br/sala-de-imprensa/saiba-como-cultivar-hortas-em-pequenos-espacos-3063).

<a name="medicine-health"></a>

### Medicine and health / Medicina e saúde

`medicine-health` · `mh01` Human body and population health · `mh02` Animal health

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="mh01-a"></a>**mh01-a** Human physiology / Fisiologia humana | organs · circulation and respiration · feedback and homeostasis | Trace circulation on a diagram or in words | [ls01-a · Connect cells to tissues / Relacione células e tecidos](#ls01-a)<br>*Also / Veja também* [Veterinary medicine / Medicina veterinária](#mh02-a) | Core |
| <a name="mh01-b"></a>**mh01-b** Health literacy and public health / Informação em saúde e saúde pública | risk · population comparisons · uncertainty and confounding | Critique a fictional health headline | [ma04-a · Check the denominator / Confira o denominador](#ma04-a) | Core |
| <a name="mh02-a"></a>**mh02-a** Veterinary medicine / Medicina veterinária | species differences · animal welfare · comparative physiology | Draft questions for a veterinarian from a fictional case | [mh01-a · Compare species carefully / Compare espécies com cuidado](#mh01-a) | Core |

Require qualified clinical review, including a veterinarian for animal health. Check current guidance, jurisdiction, species and uncertainty. Use fictional cases and cleared illustrations. Keep education general. Exclude individual diagnosis, treatment, dosing or unsupervised procedures. [NIH heart anatomy](https://www.nhlbi.nih.gov/health/heart/anatomy), [AAVMC veterinary framework](https://www.aavmc.org/resource/cbve-competency-framework/), [NHS editorial review](https://www.nhs.uk/our-policies/content-policy/).

<a name="technology-engineering"></a>

### Technology and engineering / Tecnologia e engenharia

`technology-engineering` · `te01` Electronics · `te02` Computing and software · `te03` Engineering design · `te04` Craft and fabrication · `te05` Scientific instruments

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="te01-a"></a>**te01-a** Electronics design / Projeto de circuitos eletrônicos | components · circuits · constraints and tradeoffs | Compare two virtual sensor designs | [ph01-c · Explain induction / Explique a indução](#ph01-c) | Core |
| <a name="te01-b"></a>**te01-b** Sensing and signals / Sensores e sinais | pickup · signal chain · fidelity and noise | Compare two simulated pickup traces | [ph01-b · Connect string motion to a pickup / Relacione a vibração da corda ao captador](#ph01-b)<br>*Also / Veja também* [Electricity and magnetism / Eletricidade e magnetismo](#ph01-c) · [Mixing / Mixagem](#mu02-b) | Pilot |
| <a name="te02-a"></a>**te02-a** Software development principles / Princípios de desenvolvimento de software | instructions · functions and data · algorithms and complexity | Trace a program by hand or run a local example | [te03-a · Update a model / Atualize um modelo](#te03-a)<br>*Also / Veja também* [Logic and proof / Lógica e demonstrações](#ma03-b) | Core |
| <a name="te02-b"></a>**te02-b** Software engineering / Engenharia de software | requirements · tests and version control · architecture and maintenance | Review a fictional change and its tests | [ma03-b · Test a claim / Teste uma afirmação](#ma03-b) | Core |
| <a name="te03-a"></a>**te03-a** Spacecraft design and simulation / Projeto e simulação de veículos espaciais | mission sketch · motion model · numerical stability | Compare two original flight storyboards or tables | [ar01-b · Show the trajectory / Mostre a trajetória](#ar01-b)<br>*Uses / Usa* [Motion and gravity / Movimento e gravidade](#ph01-a)<br>*Also / Veja também* [Software development principles / Princípios de desenvolvimento de software](#te02-a) | Pilot |
| <a name="te04-a"></a>**te04-a** Woodworking / Marcenaria | grain · joints and plans · movement and tolerance | Annotate a joint design on paper | [ph02-a · Explain material choices / Explique a escolha do material](#ph02-a)<br>*Also / Veja também* [Number sense / Noção de número](#ma01-a) | Core |
| <a name="te04-b"></a>**te04-b** Metalworking / Trabalho com metais | materials · drawings and tolerances · failure analysis | Compare mock part drawings | [ma02-b · Read the geometry / Interprete a geometria](#ma02-b)<br>*Also / Veja também* [Chemistry and materials / Química e materiais](#ph02-a) | Core |
| <a name="te05-a"></a>**te05-a** Use of lab equipment / Uso de equipamentos de laboratório | instrument purpose · scales and units · calibration uncertainty | Read a virtual balance and flag uncertain digits | [ma01-a · Check units / Confira as unidades](#ma01-a) | Core |
| <a name="te05-b"></a>**te05-b** Scientific imaging / Imagens científicas | microscope and satellite views · scale bars · artifacts and processing | Annotate a synthetic image or a text grid | [ma04-b · Explain a color scale / Explique uma escala de cores](#ma04-b)<br>*Also / Veja também* [Light and optics / Luz e óptica](#ph01-d) · [Biology and cells / Biologia e células](#ls01-a) | Core |

Engineers and maintainers verify assumptions, tests and code licenses. Imaging specialists check scales, processing and original or cleared source data. Require a qualified local lab or trade instructor for equipment and hazard review. Use virtual or paper exercises here. Real equipment work needs appropriate supervision, current model manuals and local safety guidance. [MIT circuits](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/), [Penn State pickups](https://www.acs.psu.edu/drussell/guitars/pickups.html), [CS2023](https://csed.acm.org/knowledge-areas/), [NASA image interpretation](https://science.nasa.gov/earth/earth-observatory/how-to-interpret-a-satellite-image/).

Check regional safety context with [Brazil’s MTE, NR-10 and NR-12](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes) and OSHA overviews of [laboratories](https://www.osha.gov/laboratories), [electrical work](https://www.osha.gov/electrical), [woodworking](https://www.osha.gov/woodworking) and [machine guarding](https://www.osha.gov/machine-guarding). Confirm applicability locally.

<a name="arts-media"></a>

### Arts and creative production / Artes e produção criativa

`arts-media` · `ar01` Visual storytelling · `ar02` Art, design and performance

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="ar01-a"></a>**ar01-a** Stories from observations / Histórias a partir de observações | observation · sequence · alternate interpretations | Tell a leaf story in prose or sketches | [pe02-b · Change the narrator / Mude o narrador](#pe02-b)<br>*Uses / Usa* [Time intervals / Intervalos de tempo](#ma01-b)<br>*Also / Veja também* [Prose and nonfiction / Prosa e não ficção](#pe02-c) | Pilot |
| <a name="ar01-b"></a>**ar01-b** Animation and film / Animação e cinema | frames · keyframes · interpolation and pacing | Storyboard two versions of one motion | [ma03-a · Describe changes in speed / Descreva mudanças de velocidade](#ma03-a)<br>*Also / Veja também* [Geometry and linear algebra / Geometria e álgebra linear](#ma02-b) · [Spacecraft design and simulation / Projeto e simulação de veículos espaciais](#te03-a) · [Fiction and story structure / Ficção e estrutura narrativa](#pe02-b) | Pilot |
| <a name="ar02-a"></a>**ar02-a** Visual arts and design / Artes visuais e design | shape and contrast · composition · visual rhetoric | Redesign a poster and write its description | [pe04-a · Examine framing / Examine o enquadramento](#pe04-a) | Core |
| <a name="ar02-b"></a>**ar02-b** Performance and entertainment / Artes cênicas e entretenimento | gesture · scene and rhythm · interactive storytelling | Write or stage two endings privately | [pe02-b · Change viewpoint / Mude o ponto de vista](#pe02-b) | Expand |

Artists and accessibility reviewers check interpretive choices, cultural context and equivalents. Obtain asset permissions and performer consent. Mark fictional transitions. [National Core Arts Standards](https://www.nationalartsstandards.org/), [Web Animations §5.3.1, working draft](https://www.w3.org/TR/web-animations-1/).

<a name="music"></a>

### Music and sound / Música e som

`music` · `mu01` Musical structure and sound · `mu02` Arrangement and production

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="mu01-a"></a>**mu01-a** Music theory / Teoria musical | pulse and pitch · rhythm and harmony · form and analysis | Group a rhythmic grid visually or in words | [ma01-a · Compare ratios / Compare proporções](#ma01-a)<br>*Also / Veja também* [Poetry / Poesia](#pe02-d) | Core |
| <a name="mu01-b"></a>**mu01-b** Instrument timbre / Timbre dos instrumentos | vibration · spectrum and envelope · timbre perception | Compare fictional attack curves or text descriptions | [ph01-b · Distinguish pitch and frequency / Diferencie altura e frequência](#ph01-b)<br>*Also / Veja também* [Orchestration / Orquestração](#mu02-a) | Pilot |
| <a name="mu02-a"></a>**mu02-a** Orchestration / Orquestração | instrument families · registers · voicing and balance | Plan two contrasting ensembles on a chart | [mu01-b · Contrast timbres / Compare timbres](#mu01-b) | Core |
| <a name="mu02-b"></a>**mu02-b** Mixing / Mixagem | levels and space · masking and equalization · playback across devices | Describe a mixer or compare level tables | [te01-b · Follow the signal / Acompanhe o sinal](#te01-b) | Core |

Musicians, acousticians and audio engineers check conventions, cultural scope, listening safety and visual or text alternatives. Use original or explicitly cleared scores, performances and recordings, with rights checked separately. Reference pages guide scope only. [UNSW timbre](https://www.animations.physics.unsw.edu.au/jw/sound-pitch-loudness-timbre.htm), [Open Music Theory](https://viva.pressbooks.pub/openmusictheory/), Berklee outlines for [orchestration](https://online.berklee.edu/courses/orchestration-1) and [mixing](https://online.berklee.edu/courses/art-of-mixing).

<a name="people"></a>

### People, cultures and everyday skills / Pessoas, culturas e cotidiano

`people` · `pe01` Psychology and behavior · `pe02` Language arts · `pe03` History, philosophy and religion · `pe04` Media and dialogue · `pe05` Everyday life and safety

| Cluster · English / pt-BR | Introductory · intermediate · advanced | Practical option | Connection · English / pt-BR | Priority |
| --- | --- | --- | --- | --- |
| <a name="pe01-a"></a>**pe01-a** Psychology / Psicologia | perception · memory and learning · bias and replication | Critique a fictional attention study | [ma04-a · Check sample bias / Examine o viés da amostra](#ma04-a)<br>*Also / Veja também* [Recognizing media bias / Identificação de vieses na mídia](#pe04-a) | Core |
| <a name="pe02-a"></a>**pe02-a** English language arts and critical reading / Língua inglesa e leitura crítica | sounds and words · inference and evidence · rhetoric and evaluation | Annotate an original paragraph or listen with a transcript | [pe04-a · Separate fact and opinion / Diferencie fato de opinião](#pe04-a) | Core |
| <a name="pe02-b"></a>**pe02-b** Fiction and story structure / Ficção e estrutura narrativa | character and setting · plot and viewpoint · nonlinear forms | Write a mystery or retell a folktale as a script or comic | [ar01-b · Plan a scene / Planeje uma cena](#ar01-b)<br>*Also / Veja também* [Stories from observations / Histórias a partir de observações](#ar01-a) · [Performance and entertainment / Artes cênicas e entretenimento](#ar02-b) | Core |
| <a name="pe02-c"></a>**pe02-c** Prose and nonfiction / Prosa e não ficção | sentence · paragraph and argument · genre and voice | Turn field notes into a letter, essay or report | [ar01-a · Distinguish fact and invention / Distinga fato e invenção](#ar01-a)<br>*Also / Veja também* [Brazilian Portuguese and translation / Português brasileiro e tradução](#pe02-e) | Core |
| <a name="pe02-d"></a>**pe02-d** Poetry / Poesia | image and sound · meter and line breaks · form and experimentation | Draft free verse, then explore a sonnet form | [mu01-a · Compare rhythm / Compare ritmos](#mu01-a) | Core |
| <a name="pe02-e"></a>**pe02-e** Brazilian Portuguese and translation / Português brasileiro e tradução | oral language · register and variation · translation choices | Write an original crônica and discuss alternate wording | [pe02-c · Compare genres / Compare gêneros](#pe02-c) | Core |
| <a name="pe03-a"></a>**pe03-a** World history and regimes / História mundial e regimes políticos | time and place · rise and fall of regimes · competing causal accounts | Compare two regions using archives and oral histories | [pe04-a · Identify source framing / Identifique o enfoque da fonte](#pe04-a)<br>*Also / Veja também* [History of religions / História das religiões](#pe03-b) · [Civics and society / Cidadania e sociedade](#pe05-b) | Core |
| <a name="pe03-b"></a>**pe03-b** History of religions / História das religiões | origins · spread and decline of religions · revival and power | Compare two contextualized accounts on a map | [pe03-a · Trace power shifts / Acompanhe mudanças de poder](#pe03-a)<br>*Also / Veja também* [Comparative theology / Teologia comparada](#pe03-c) | Core |
| <a name="pe03-c"></a>**pe03-c** Comparative theology / Teologia comparada | belief and practice · doctrines across traditions · internal disagreement and interpretation | Contrast two attributed readings without prescribing belief | [pe03-b · Situate changing traditions / Contextualize tradições em transformação](#pe03-b) | Core |
| <a name="pe03-d"></a>**pe03-d** Schools of thought / Correntes de pensamento | questions · Stoicism and Confucianism · competing accounts of knowledge | Map an argument across two schools | [ts01-a · Compare standards of evidence / Compare critérios de evidência](#ts01-a)<br>*Also / Veja também* [Opposing viewpoints and constructive debate / Pontos de vista diferentes e debate construtivo](#pe04-b) | Core |
| <a name="pe04-a"></a>**pe04-a** Recognizing media bias / Identificação de vieses na mídia | author and audience · framing and omission · lateral verification | Compare two fictional headlines against one record | [pe01-a · Question first impressions / Questione a primeira impressão](#pe01-a)<br>*Also / Veja também* [Data interpretation and visualization / Interpretação e visualização de dados](#ma04-b) · [Visual arts and design / Artes visuais e design](#ar02-a) · [English language arts and critical reading / Língua inglesa e leitura crítica](#pe02-a) · [World history and regimes / História mundial e regimes políticos](#pe03-a) | Core |
| <a name="pe04-b"></a>**pe04-b** Opposing viewpoints and constructive debate / Pontos de vista diferentes e debate construtivo | listen and restate · evidence and rebuttal · recognize bad-faith tactics | Respond to a straw man or shifting criteria, or disengage | [pe03-d · Examine assumptions / Examine pressupostos](#pe03-d)<br>*Also / Veja também* [Personal safety and self-defense / Segurança e defesa pessoal](#pe05-a) | Core |
| <a name="pe05-a"></a>**pe05-a** Personal safety and self-defense / Segurança e defesa pessoal | boundaries · de-escalation and exit · context and risk limits | Choose safe distance, withdrawal or help in a text scenario | [pe04-b · Know when to stop / Saiba quando parar](#pe04-b) | Core |
| <a name="pe05-b"></a>**pe05-b** Civics and society / Cidadania e sociedade | community · institutions · competing accounts of social change | Compare two fictional civic proposals | [pe03-a · Examine institutions / Examine instituições](#pe03-a) | Expand |
| <a name="pe05-c"></a>**pe05-c** Economics and everyday numeracy / Economia e matemática do dia a dia | needs and resources · prices and budgets · tradeoffs and uncertainty | Compare fictional budgets on paper | [ma01-a · Relate prices to units / Relacione preços e unidades](#ma01-a) | Expand |

Use current syntheses and original, licensed or verified public-domain texts. Check each edition, translation, archive item and image separately. Include affected and underrepresented perspectives. Critique claims without ranking people or beliefs.

- **Psychology and writing.** A psychologist checks the limits of population evidence. Clinical applications also need clinical review. English and Brazilian Portuguese educators check reading, writing, register and original forms. [APA psychology](https://www.apa.org/about/policy/undergraduate-psychology-major), [NCTE language arts](https://ncte.org/resources/standards/ncte-ira-standards-for-the-english-language-arts/), [Brazilian BNCC §4.1.1](https://basenacionalcomum.mec.gov.br/images/BNCC_EI_EF_110518_versaofinal_site.pdf).
- **Histories and worldviews.** Historians and scholars of religion check chronology, primary-source context, disagreement within traditions and distinctions between theological and historical claims. Compare accounts across Africa, Asia, the Americas, Europe and Oceania. [National Archives](https://www.archives.gov/education/lessons/worksheets), [UNESCO General History of Africa](https://www.unesco.org/en/general-history-africa), [Harvard religious literacy](https://rpl.hds.harvard.edu/what-we-do/our-approach/core-principles).
- **Media and disagreement.** A media educator and facilitator check provenance and fair representation. Restate the strongest opposing argument, agree on an evidence standard, name observable tactics without guessing motives and allow exit. Weight claims by evidence. [UNESCO media literacy](https://www.unesco.org/en/query-list/m/media-and-information-literacy), [Civic Online Reasoning](https://cor.inquirygroup.org/), [Stanford on fallacies](https://plato.stanford.edu/entries/fallacies/), [Council of Europe discussion guidance](https://www.coe.int/en/web/campaign-free-to-speak-safe-to-learn/addressing-controversial-issues).
- **Safety and daily life.** A local violence-prevention specialist checks non-contact choices, disability access and paths to help. Leave physical skills to qualified in-person instructors. Use fictional scenarios only. [CISA de-escalation, p. 1](https://www.cisa.gov/sites/default/files/2025-03/De-escalation%20Series_3-De-escalate%20508_20250318.pdf). A local social science educator checks civic and budget examples.

## Trial routes for the reader

- **Open a word.** From `ph01-b`, offer timing a vibration ([math](#ma01-b)), explaining a pickup ([electronics](#te01-b)) and distinguishing pitch from timbre ([music](#mu01-b)). A shared word never merges those meanings. Check incoming and outgoing reasons against the same IDs in the list and network.
- **Switch languages.** Search `germinacao` for `germinação`. Open a Brazilian original without an English body, then add English. Keep the original ID, passage and return focus. Render a fictional length as `2.5 cm` or `2,5 cm` from the same value. Count only the language actually reviewed.
- **Start at the end.** Open the [leaf story](#ar01-a) first. Read its table in text, explore two terms, switch language, return twice and clear local history. The same activities, terms and sources must still open.

## How to update coverage

1. **Planned.** Add a durable key, learner question, four entry options, a reason to follow a related link in both languages, source candidates, responsible reviewer role and priority. The scope references above guide research. They grant no permission to copy or redistribute.
2. **Draft.** For each real slice, record cluster, language, depth, format, record ID, exact revision and commit, claim and source locators, date checked and rights entry. Link an accessible text alternative. Split differing language, depth or format states into separate evidence rows. Report each state separately and name each remaining gap.
3. **Reviewed.** Require independent subject and language decisions on the exact revision, a recorded review date and basis, specialist sign-off where applicable, and cleared rights for text, adaptations, data and each asset. Preserve confidential evidence separately. Reopen affected reviews after material changes. Do not upgrade a cluster on the strength of one reviewed slice.
4. **Published.** Record the owner's separate authorization, edition and anonymously reachable link. Check the same passage online, on a mirror and offline with attribution intact. On withdrawal, keep a notice and revision history, remove publication credit and recompute the counts. Follow the [editorial workflow](editorial.md).

**Next expansion checks.** Audit missing regions, Indigenous knowledge with community guidance and permission, world languages and sign languages, disability perspectives, advanced mathematics, social sciences and additional trades. Invite new proposals without treating this map as an exhaustive curriculum.
