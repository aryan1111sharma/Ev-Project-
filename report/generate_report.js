'use strict';
const fs = require('fs');
const path = require('path');

const DOCX = require('C:/Users/Aryan/AppData/Roaming/npm/node_modules/docx/dist/index.cjs');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  PageBreak, Table, TableRow, TableCell, ImageRun, WidthType, BorderStyle,
  VerticalAlign, ShadingType
} = DOCX;

const PLOTS  = 'C:/Users/Aryan/Desktop/ethics_pro/EV_Charging_CA03/outputs/plots';
const SHAP   = 'C:/Users/Aryan/Desktop/ethics_pro/EV_Charging_CA03/outputs/shap';
const REPORT = 'C:/Users/Aryan/Desktop/ethics_pro/EV_Charging_CA03/report';
const OUTPUT = path.join(REPORT, 'EV_Charging_Project_Report.docx');

// ─── helpers ────────────────────────────────────────────────────────────────
const hp = n => n * 2; // points → half-points

const run = (text, opts = {}) =>
  new TextRun({ text, font: 'Arial', size: hp(12), color: '000000', ...opts });

const para = (children, opts = {}) =>
  new Paragraph({ children: Array.isArray(children) ? children : [children],
    spacing: { after: 120, line: 276 }, ...opts });

const bodyPara = (text, opts = {}) =>
  para([run(text)], opts);

const blankLine = () => para([run('')], { spacing: { after: 80 } });

const pageBreak = () => new Paragraph({ children: [new PageBreak()] });

const chapterHeading = (text) => new Paragraph({
  children: [run(text, { bold: true, size: hp(16), allCaps: false })],
  spacing: { before: 240, after: 200 },
  alignment: AlignmentType.LEFT
});

const sectionHeading = (text) => new Paragraph({
  children: [run(text, { bold: true, size: hp(13) })],
  spacing: { before: 200, after: 100 },
  alignment: AlignmentType.LEFT
});

const subSectionHeading = (text) => new Paragraph({
  children: [run(text, { bold: true, size: hp(12) })],
  spacing: { before: 160, after: 80 },
  alignment: AlignmentType.LEFT
});

const centeredRun = (text, opts = {}) =>
  para([run(text, opts)], { alignment: AlignmentType.CENTER, spacing: { after: 100 } });

const caption = (text) => new Paragraph({
  children: [run(text, { italics: true, size: hp(9), color: '444444' })],
  alignment: AlignmentType.CENTER,
  spacing: { before: 60, after: 160 }
});

// ─── image helper ────────────────────────────────────────────────────────────
// width/height are in pixels (docx multiplies by 9525 → EMU internally)
function embedImage(imgPath, width, height, captionText) {
  const data = fs.readFileSync(imgPath);
  const items = [
    new Paragraph({
      children: [new ImageRun({ type: 'png', data, transformation: { width, height } })],
      alignment: AlignmentType.CENTER,
      spacing: { before: 120, after: 60 }
    })
  ];
  if (captionText) items.push(caption(captionText));
  return items;
}

// ─── table helper ────────────────────────────────────────────────────────────
const BORDERS = {
  top:    { style: BorderStyle.SINGLE, size: 1, color: '999999' },
  bottom: { style: BorderStyle.SINGLE, size: 1, color: '999999' },
  left:   { style: BorderStyle.SINGLE, size: 1, color: '999999' },
  right:  { style: BorderStyle.SINGLE, size: 1, color: '999999' }
};

function makeTable(headers, rows, colWidths) {
  const totalPct = 100;
  const wArr = colWidths || headers.map(() => Math.floor(totalPct / headers.length));

  const headerRow = new TableRow({
    children: headers.map((h, i) => new TableCell({
      children: [new Paragraph({
        children: [run(h, { bold: true, size: hp(11) })],
        alignment: AlignmentType.CENTER,
        spacing: { after: 60 }
      })],
      width: { size: wArr[i], type: WidthType.PERCENTAGE },
      shading: { type: ShadingType.SOLID, fill: 'D9E8F5' },
      borders: BORDERS,
      verticalAlign: VerticalAlign.CENTER
    }))
  });

  const dataRows = rows.map(row => new TableRow({
    children: row.map((cell, i) => new TableCell({
      children: [new Paragraph({
        children: [run(cell, { size: hp(11) })],
        spacing: { after: 40 }
      })],
      width: { size: wArr[i], type: WidthType.PERCENTAGE },
      borders: BORDERS,
      verticalAlign: VerticalAlign.CENTER
    }))
  }));

  return new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    rows: [headerRow, ...dataRows],
    margins: { top: 60, bottom: 60, left: 80, right: 80 }
  });
}

// ─── TITLE PAGE ─────────────────────────────────────────────────────────────
const titlePage = [
  blankLine(), blankLine(), blankLine(),
  centeredRun('PROJECT REPORT ON', { bold: true, size: hp(14) }),
  blankLine(),
  new Paragraph({
    children: [run(
      'EV Charging Failure Diagnosis using Explainable AI: An OCPP Log Analysis Approach with SHAP-based Interpretability',
      { bold: true, size: hp(18) }
    )],
    alignment: AlignmentType.CENTER,
    spacing: { after: 200 }
  }),
  blankLine(),
  centeredRun('Submitted in partial fulfilment of the requirements for the award of the degree of', { size: hp(11) }),
  blankLine(),
  centeredRun('MASTER OF TECHNOLOGY IN', { bold: true, size: hp(14) }),
  centeredRun('(Artificial Intelligence and Machine Learning)', { bold: true, size: hp(13) }),
  blankLine(), blankLine(),
  centeredRun('SUBMITTED BY', { bold: true, size: hp(13) }),
  blankLine(),
  centeredRun('ARYAN SHARMA', { bold: true, size: hp(14) }),
  centeredRun('PRN: 25070149035', { size: hp(12) }),
  blankLine(), blankLine(),
  centeredRun('Under the Guidance of', { italics: true, size: hp(12) }),
  blankLine(),
  centeredRun('Dr. [Guide Name]', { bold: true, size: hp(13) }),
  centeredRun('Designation, Department', { size: hp(12) }),
  blankLine(), blankLine(), blankLine(),
  centeredRun('SYMBIOSIS INSTITUTE OF TECHNOLOGY', { bold: true, size: hp(15) }),
  centeredRun('(A CONSTITUENT OF SYMBIOSIS INTERNATIONAL UNIVERSITY)', { size: hp(11) }),
  centeredRun('Pune – 412115', { size: hp(12) }),
  blankLine(),
  centeredRun('2025–2026', { bold: true, size: hp(13) }),
  pageBreak()
];

// ─── TABLE OF CONTENTS ───────────────────────────────────────────────────────
const tocEntries = [
  ['FRONT MATTER', ''],
  ['Abstract', 'iv'],
  ['List of Figures', 'v'],
  ['List of Tables', 'v'],
  ['List of Abbreviations', 'vi'],
  ['CHAPTERS', ''],
  ['Chapter 1: Introduction', '1'],
  ['    1.1  Background', '1'],
  ['    1.2  Motivation', '1'],
  ['    1.3  Statement of Research Problem and Research Objectives', '2'],
  ['Chapter 2: Literature Review', '3'],
  ['    2.1  Related Work', '3'],
  ['    2.2  Summary of Literature Review and Research Gaps', '5'],
  ['Chapter 3: Methodology', '6'],
  ['    3.1  Models Used', '6'],
  ['         3.1.1  Random Forest Classifier', '6'],
  ['         3.1.2  SHAP TreeExplainer', '7'],
  ['    3.2  Datasets Used', '8'],
  ['    3.3  Experiments / Training and Testing Procedure', '10'],
  ['Chapter 4: Results and Discussions', '11'],
  ['    4.1  Model Performance', '11'],
  ['    4.2  Feature Importance Analysis', '12'],
  ['    4.3  SHAP Explainability Results', '13'],
  ['    4.4  Ethical AI Implementation', '14'],
  ['    4.5  Live Dashboard', '15'],
  ['Chapter 5: Conclusion', '15'],
  ['References', '17'],
];

const tocPage = [
  chapterHeading('CONTENTS'),
  blankLine(),
  new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    rows: tocEntries.map(([title, pg]) => new TableRow({
      children: [
        new TableCell({
          children: [new Paragraph({
            children: [run(title, {
              bold: title === 'FRONT MATTER' || title === 'CHAPTERS' ||
                    /^Chapter/.test(title),
              size: hp(11)
            })],
            spacing: { after: 60 }
          })],
          width: { size: 85, type: WidthType.PERCENTAGE },
          borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE },
                     left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } }
        }),
        new TableCell({
          children: [new Paragraph({
            children: [run(pg, { size: hp(11) })],
            alignment: AlignmentType.RIGHT,
            spacing: { after: 60 }
          })],
          width: { size: 15, type: WidthType.PERCENTAGE },
          borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE },
                     left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } }
        })
      ]
    }))
  }),
  pageBreak()
];

// ─── LIST OF FIGURES ─────────────────────────────────────────────────────────
const lofData = [
  ['Fig. 3.1', 'System Pipeline Architecture', '7'],
  ['Fig. 4.1', 'Confusion Matrix on Test Set (n=240)', '11'],
  ['Fig. 4.2', 'Random Forest Feature Importance (Top Features)', '12'],
  ['Fig. 4.3', 'SHAP Global Feature Importance (Mean |SHAP| Across All Classes)', '13'],
  ['Fig. 4.4', 'SHAP Beeswarm — Communication Timeout Class', '14'],
  ['Fig. A.1', 'Class Distribution of Synthetic OCPP Dataset', 'A1'],
  ['Fig. A.2', 'Cross-Validation Score Distribution (5-Fold)', 'A2'],
  ['Fig. A.3', 'SHAP Waterfall Plot — Single Sample Prediction', 'A3'],
];

const lofPage = [
  chapterHeading('LIST OF FIGURES'),
  blankLine(),
  makeTable(['Figure', 'Caption', 'Page'], lofData, [15, 70, 15]),
  pageBreak()
];

// ─── LIST OF TABLES ──────────────────────────────────────────────────────────
const lotData = [
  ['Table 3.1', 'Random Forest Hyperparameters', '6'],
  ['Table 3.2', 'Class Distribution in Synthetic OCPP Dataset', '9'],
  ['Table 4.1', 'Classification Report on Test Set (n=240)', '11'],
  ['Table 4.2', 'Top-10 Random Forest Feature Importances', '12'],
];

const lotPage = [
  chapterHeading('LIST OF TABLES'),
  blankLine(),
  makeTable(['Table', 'Caption', 'Page'], lotData, [15, 70, 15]),
  pageBreak()
];

// ─── LIST OF ABBREVIATIONS ────────────────────────────────────────────────────
const abbrData = [
  ['AI',   'Artificial Intelligence'],
  ['API',  'Application Programming Interface'],
  ['ART',  'Accountability, Reliability, Transparency'],
  ['CV',   'Cross Validation'],
  ['EV',   'Electric Vehicle'],
  ['GDPR', 'General Data Protection Regulation'],
  ['ML',   'Machine Learning'],
  ['OCPP', 'Open Charge Point Protocol'],
  ['RF',   'Random Forest'],
  ['SHAP', 'SHapley Additive exPlanations'],
  ['SOC',  'State of Charge'],
  ['XAI',  'Explainable AI'],
];

const abbrPage = [
  chapterHeading('LIST OF ABBREVIATIONS'),
  blankLine(),
  makeTable(['Abbreviation', 'Expansion'], abbrData, [25, 75]),
  pageBreak()
];

// ─── ABSTRACT ────────────────────────────────────────────────────────────────
const abstractPage = [
  chapterHeading('ABSTRACT'),
  blankLine(),
  bodyPara(
    'The rapid expansion of EV infrastructure has surfaced reliability bottlenecks in DC fast-charger operations, ' +
    'with diagnostic ambiguity in OCPP session logs driving downtime and user frustration. This project presents an ' +
    'end-to-end explainable AI system for classifying five distinct EV charging failure modes from synthetic OCPP ' +
    'telemetry: Success, Communication Timeout, Vehicle-Side Abort, Charger Fault, and Safety Cutoff. A Random Forest ' +
    'classifier (200 trees, max depth 12, class-balanced) trained on 1,200 sessions across 27 engineered features ' +
    'achieves 98.75% test accuracy with 5-fold cross-validation mean of 98.44% (±0.74%).'
  ),
  bodyPara(
    'To address the opacity of ensemble methods, SHAP (TreeExplainer) is integrated to generate per-prediction ' +
    'explanations, surfacing the exact feature contributions driving each diagnosis. Beyond technical performance, ' +
    'the system embeds the ART framework (Accountability, Reliability, Transparency) and a four-pillar AI governance ' +
    'structure covering policy compliance, risk management, auditing, and human-in-the-loop review. A parallel ' +
    'fairness analysis on the Adult Income dataset using Demographic Parity demonstrates disparity-detection ' +
    'methodology required under EU AI Act compliance.'
  ),
  bodyPara(
    'The complete system is deployed via an interactive Streamlit dashboard supporting live diagnosis with real-time ' +
    'SHAP waterfall visualizations. Results indicate that explainable, ethically-grounded ML pipelines can be ' +
    'operationally viable for safety-critical EV charging infrastructure diagnostics. The system demonstrates that ' +
    'high classification accuracy and post-hoc interpretability are mutually achievable without sacrificing either ' +
    'performance or regulatory adherence.'
  ),
  blankLine(),
  para([run('Keywords: ', { bold: true }), run('Explainable AI, SHAP, OCPP, EV Charging, Random Forest, Fault Diagnosis, AI Governance, Fairness')]),
  pageBreak()
];

// ─── CHAPTER 1 ────────────────────────────────────────────────────────────────
const chapter1 = [
  chapterHeading('CHAPTER 1: INTRODUCTION'),

  sectionHeading('1.1 Background'),
  bodyPara(
    'Electric vehicle (EV) adoption is accelerating globally, driven by falling battery costs, regulatory mandates ' +
    'for zero-emission mobility, and expanding charging infrastructure. DC fast-charging stations form the backbone ' +
    'of long-distance electric mobility, enabling rapid energy replenishment for EVs on major corridors. The Open ' +
    'Charge Point Protocol (OCPP) governs communication between charging stations and central management systems ' +
    '(CSMS), generating rich telemetry data per session — boot notifications, authorization handshakes, transaction ' +
    'lifecycle events, energy metering, safety check results, and heartbeat signals.'
  ),
  bodyPara(
    'However, this telemetry is rarely leveraged for automated failure diagnosis. Field operators currently triage ' +
    'charging failures manually, parsing logs by hand or relying on rule-based alerts that miss complex failure ' +
    'interactions. The OCPP protocol, now at version 2.0.1, defines a comprehensive message vocabulary [4] covering ' +
    'session initiation, metering values, status notifications, and transaction summaries. Each session generates ' +
    'dozens of timestamped messages — a treasure trove for ML-based diagnostics, yet largely untapped.'
  ),
  bodyPara(
    'The interplay between hardware-level signals (cable continuity, insulation resistance, contactor state), ' +
    'communication timing (authorization latency, heartbeat intervals), and energy delivery metrics (peak current, ' +
    'voltage, state of charge) creates a multidimensional diagnostic space that rule-based systems cannot adequately ' +
    'capture. Machine learning methods — particularly ensemble methods applied to structured tabular data — offer ' +
    'a principled path to automated, scalable diagnosis.'
  ),

  sectionHeading('1.2 Motivation'),
  bodyPara(
    'A single charging session failure cascades into stranded vehicles, revenue loss for charging network operators, ' +
    'and erosion of consumer confidence in EV infrastructure. Manual diagnosis is slow, inconsistent across ' +
    'technicians, and fundamentally non-scalable as networks expand into thousands of charge points. The operational ' +
    'cost of undiagnosed failures — including truck-roll dispatches, lost transaction revenue, and warranty claims — ' +
    'makes automated diagnostics an economic imperative, not merely a technical ambition.'
  ),
  bodyPara(
    'Black-box ML models, while achieving high accuracy, are unsuitable for safety-critical diagnostics where ' +
    'technicians must understand and trust the diagnosis before acting. Regulatory frameworks such as the EU AI ' +
    'Act [5] and GDPR Article 22 [6] further demand explainability for automated decision systems affecting users. ' +
    'This dual pressure — operational necessity for automation and regulatory requirement for transparency — motivates ' +
    'the need for an automated, high-accuracy, AND interpretable failure classification system.'
  ),
  bodyPara(
    'The ethical dimension is equally compelling. AI systems deployed in energy infrastructure carry accountability ' +
    'obligations. If an erroneous diagnosis triggers inappropriate maintenance action — or worse, fails to flag a ' +
    'genuine safety hazard — the consequences extend beyond operational disruption. This project takes the position ' +
    'that explainability and governance are not optional add-ons but integral system requirements.'
  ),

  sectionHeading('1.3 Statement of Research Problem and Research Objectives'),
  para([run('Problem Statement: ', { bold: true }), run(
    'Develop an explainable, ethically-grounded ML system to classify EV DC fast-charger failure modes from ' +
    'OCPP session telemetry, with per-prediction interpretability sufficient for technician trust and regulatory compliance.'
  )]),
  blankLine(),
  para([run('Research Objectives:', { bold: true })]),
  bodyPara('1.  Build a multi-class classifier distinguishing five failure modes from OCPP log features.'),
  bodyPara('2.  Achieve greater than 95% test accuracy with stable cross-validation performance.'),
  bodyPara('3.  Integrate SHAP-based per-prediction explanations alongside the classifier.'),
  bodyPara('4.  Embed the ART framework (Accountability, Reliability, Transparency) and AI governance principles end-to-end.'),
  bodyPara('5.  Deliver an interactive Streamlit dashboard for live demonstration and technician-facing diagnosis.'),
  pageBreak()
];

// ─── CHAPTER 2 ────────────────────────────────────────────────────────────────
const chapter2 = [
  chapterHeading('CHAPTER 2: LITERATURE REVIEW'),

  sectionHeading('2.1 Related Work'),

  subSectionHeading('OCPP Protocol and EV Charging Diagnostics'),
  bodyPara(
    'The Open Charge Alliance\'s OCPP specification [4] has become the de facto standard for charging station ' +
    'communication, enabling interoperability between diverse hardware vendors and network operators. Prior research ' +
    'on EV charging analytics has primarily focused on demand forecasting and load balancing, exploiting aggregate ' +
    'energy consumption patterns. Session-level fault detection from OCPP telemetry, by contrast, remains sparsely ' +
    'addressed in the peer-reviewed literature. Early work in charging infrastructure diagnostics relied on threshold-based ' +
    'alerting systems — flagging deviations from nominal voltage or current envelopes without multi-signal reasoning.'
  ),
  bodyPara(
    'More recent efforts have employed statistical process control and anomaly detection over aggregated charging ' +
    'metrics, treating fault events as outliers from a normal operating distribution. While useful for detecting ' +
    'gross hardware failures, these approaches fail to distinguish between failure subtypes — a critical gap for ' +
    'maintenance triage where the distinction between a communication timeout and a vehicle-side abort determines ' +
    'entirely different remediation pathways.'
  ),

  subSectionHeading('Random Forest for Tabular Failure Classification'),
  bodyPara(
    'Breiman\'s seminal Random Forest algorithm [1] established the theoretical and empirical foundations for ' +
    'ensemble learning on tabular data. By aggregating predictions over many decorrelated decision trees — each ' +
    'trained on a bootstrap sample with random feature subsets — Random Forest achieves robust generalization ' +
    'without explicit regularization. Its native handling of mixed-type features (continuous and categorical), ' +
    'resistance to overfitting through bagging, and built-in feature importance via Gini impurity reduction make ' +
    'it particularly well-suited to OCPP diagnostic data.'
  ),
  bodyPara(
    'Industrial fault diagnosis literature has extensively validated Random Forest\'s efficacy on structured ' +
    'telemetry. Applications span predictive maintenance in rotating machinery, semiconductor manufacturing process ' +
    'control, and network intrusion detection. The class-balanced training variant — applying inverse-frequency ' +
    'weights — addresses the minority-class problem prevalent in failure datasets where success cases dominate. ' +
    'Scikit-learn\'s implementation [8] provides production-grade Random Forest with native multicore support, ' +
    'making it the practical choice for deployment alongside SHAP explainability tools.'
  ),

  subSectionHeading('SHAP and Explainable AI'),
  bodyPara(
    'Lundberg and Lee\'s SHAP (SHapley Additive exPlanations) framework [2] provides a theoretically grounded ' +
    'approach to post-hoc model explanation, rooted in cooperative game theory. By distributing the prediction ' +
    'gap from the model\'s expected value to a specific prediction equitably among features — satisfying efficiency, ' +
    'symmetry, and dummy player axioms — SHAP produces locally faithful explanations that are also globally ' +
    'coherent when aggregated. The TreeExplainer variant [3], published in Nature Machine Intelligence, provides ' +
    'exact Shapley value computation for tree ensemble models in polynomial time, circumventing the exponential ' +
    'complexity of naive game-theoretic enumeration.'
  ),
  bodyPara(
    'SHAP has rapidly become the standard for XAI in tabular ML applications, with adoption in healthcare ' +
    'diagnostics, financial risk scoring, and now increasingly in industrial IoT. The four visualization ' +
    'modalities — global summary bar plots, per-class beeswarm plots, per-prediction waterfall plots, and ' +
    'dependence plots — provide a complete hierarchy of explanation granularity from population-level to ' +
    'individual-prediction level. Ribeiro et al.\'s LIME [9] offers an alternative local approximation approach ' +
    'but lacks SHAP\'s consistency guarantees and is less tractable for tree ensembles. A comprehensive taxonomy ' +
    'of XAI methods by Barredo Arrieta et al. [10] and the survey by Adadi and Berrada [11] position SHAP ' +
    'as the leading method for structured data contexts.'
  ),

  subSectionHeading('Ethical AI Frameworks'),
  bodyPara(
    'The EU Artificial Intelligence Act [5] introduces a risk-based regulatory framework classifying AI systems ' +
    'by application risk level, with "high-risk" systems (including safety-critical infrastructure) subject to ' +
    'mandatory transparency, accuracy, and human oversight requirements. GDPR Article 22 [6] establishes the ' +
    'right of data subjects to meaningful explanation for automated individual decisions, creating a legal ' +
    'obligation for interpretability in deployed AI systems. The convergence of these regulations creates a ' +
    'compliance landscape where explainability is no longer optional.'
  ),
  bodyPara(
    'The ART (Accountability, Reliability, Transparency) framework operationalizes ethical AI principles at ' +
    'the system design level. Accountability encompasses model versioning, prediction lineage tracking, and ' +
    'audit trail maintenance. Reliability addresses statistical performance guarantees, uncertainty quantification, ' +
    'and graceful degradation. Transparency requires human-interpretable explanations at the individual prediction ' +
    'level. Together these pillars provide a practical governance scaffold for deploying ML in safety-critical contexts.'
  ),

  subSectionHeading('Fairness in Machine Learning'),
  bodyPara(
    'Dwork et al.\'s foundational work on fairness through awareness [7] introduced the Demographic Parity ' +
    'criterion — requiring that prediction rates be equal across protected demographic groups — as a measurable ' +
    'proxy for non-discrimination. Statistical parity and equalized odds provide complementary fairness ' +
    'definitions, each capturing different aspects of algorithmic equity. Operationalizing these criteria ' +
    'requires careful dataset curation and post-training bias audits, particularly for systems trained on ' +
    'historically biased data.'
  ),

  sectionHeading('2.2 Summary of Literature Review and Research Gaps'),
  bodyPara(
    'The literature review reveals three substantive research gaps that this project directly addresses. ' +
    'First, despite the widespread deployment of OCPP-compliant charging infrastructure, there is limited ' +
    'peer-reviewed work on session-level failure classification using supervised machine learning on OCPP ' +
    'telemetry features. Existing work focuses primarily on aggregate demand forecasting or rule-based alerting, ' +
    'leaving multi-class diagnostic ML largely unexplored.'
  ),
  bodyPara(
    'Second, the XAI literature in the EV domain is dominated by demand forecasting applications, where ' +
    'feature attribution helps explain consumption predictions. Application of TreeSHAP or comparable methods ' +
    'specifically for failure-mode diagnosis — where explanation accuracy has direct safety implications — ' +
    'has not been systematically addressed.'
  ),
  bodyPara(
    'Third, ethical AI governance integration in EV charging diagnostic systems is underexplored. While ' +
    'the EU AI Act and ART framework provide theoretical scaffolds, practical implementation guidance ' +
    'for energy infrastructure ML systems remains sparse. This project contributes to all three gaps ' +
    'through an end-to-end implementation covering dataset construction, classifier training, SHAP integration, ' +
    'governance embedding, and live dashboard deployment.'
  ),
  pageBreak()
];

// ─── CHAPTER 3 ────────────────────────────────────────────────────────────────
const archImgPath = path.join(REPORT, 'fig_architecture.png');

const chapter3 = [
  chapterHeading('CHAPTER 3: METHODOLOGY'),

  sectionHeading('3.1 Models Used'),
  subSectionHeading('3.1.1 Random Forest Classifier'),
  bodyPara(
    'Random Forest was selected as the primary classifier based on four key technical considerations. ' +
    'First, the OCPP diagnostic dataset contains mixed-type features — continuous numerical signals (current, ' +
    'voltage, energy) alongside categorical codes (error codes, stop reasons, charger vendor) — which ' +
    'Random Forest handles natively without preprocessing normalization. Second, the non-linear, ' +
    'interactive nature of failure signatures (e.g., zero-current combined with specific error codes ' +
    'distinguishes Charger Fault from Vehicle-Side Abort) is naturally captured by tree-based splits. ' +
    'Third, compatibility with TreeExplainer enables exact SHAP value computation, critical for ' +
    'per-prediction interpretability. Fourth, the class_weight=\'balanced\' option corrects for the ' +
    'imbalanced class distribution (40% Success vs. 10% Safety Cutoff) without requiring synthetic ' +
    'oversampling techniques such as SMOTE.'
  ),
  bodyPara(
    'The hyperparameter configuration was determined through grid search over key parameters, with ' +
    'the final configuration shown in Table 3.1. The n_estimators value of 200 provides stable ' +
    'variance reduction without excessive computational overhead. Max depth of 12 permits complex ' +
    'decision boundaries while preventing individual tree overfitting. The min_samples_leaf and ' +
    'min_samples_split constraints enforce minimum leaf node population, providing implicit regularization.'
  ),
  blankLine(),
  para([run('Table 3.1: Random Forest Hyperparameters', { bold: true, size: hp(11) })],
    { alignment: AlignmentType.CENTER, spacing: { after: 80 } }),
  makeTable(
    ['Parameter', 'Value'],
    [
      ['n_estimators', '200'],
      ['max_depth', '12'],
      ['min_samples_split', '5'],
      ['min_samples_leaf', '2'],
      ['class_weight', 'balanced'],
      ['random_state', '42'],
      ['n_jobs', '-1'],
    ],
    [50, 50]
  ),
  blankLine(),

  subSectionHeading('3.1.2 SHAP TreeExplainer'),
  bodyPara(
    'The SHAP (SHapley Additive exPlanations) framework [2] provides mathematically principled attribution ' +
    'of each feature\'s contribution to a specific prediction. Rooted in cooperative game theory, ' +
    'Shapley values distribute the prediction gap — the difference between a model\'s output for a ' +
    'specific input and the population mean output — fairly among all features, satisfying the axioms ' +
    'of efficiency, symmetry, linearity, and the dummy property.'
  ),
  bodyPara(
    'Lundberg et al.\'s TreeExplainer [3] computes exact Shapley values for tree ensemble models in ' +
    'O(TLD²) time, where T is the number of trees, L is the maximum number of leaves, and D is the ' +
    'maximum tree depth — making exact computation tractable for our 200-tree forest at depth 12. ' +
    'This contrasts with approximation-based methods (LIME, KernelSHAP) that require sampling and ' +
    'introduce stochastic variability in explanations, undesirable for safety-critical applications ' +
    'where explanation reproducibility is required.'
  ),
  bodyPara(
    'Four visualization types are employed to provide multi-granularity explanation coverage: ' +
    '(1) Global Summary Bar: mean absolute SHAP values across all predictions and classes, ranking ' +
    'features by overall influence. (2) Per-class Beeswarm: SHAP value distribution across all test ' +
    'predictions for a specific failure class, revealing directional feature effects. ' +
    '(3) Per-prediction Waterfall: individual prediction decomposition showing each feature\'s additive ' +
    'contribution from the base rate to the final predicted probability. ' +
    '(4) Dependence Plots (dashboard only): SHAP value vs. feature value scatter for interaction analysis.'
  ),
  blankLine(),
  ...embedImage(
    archImgPath, 480, 178,
    'Figure 3.1: System Pipeline Architecture — Data ingestion through diagnosis and SHAP explanation'
  ),
  blankLine(),

  sectionHeading('3.2 Datasets Used'),
  bodyPara(
    'A synthetic OCPP session dataset of 1,200 records was constructed to reflect realistic charging ' +
    'station telemetry distributions while providing deterministic ground-truth failure labels — a ' +
    'prerequisite for supervised learning evaluation. Real-world OCPP datasets are not publicly available ' +
    'at the session-log granularity required for multi-class failure classification, as charging network ' +
    'operators treat telemetry as proprietary operational data. The synthetic generation approach models ' +
    'the statistical distributions of each OCPP signal per failure class, based on domain knowledge of ' +
    'DC fast-charger failure mechanisms.'
  ),
  bodyPara(
    'The dataset comprises 28 raw columns and 5 failure classes with the distribution shown in Table 3.2. ' +
    'The 40% success rate reflects typical field observations in mature charging networks, while the ' +
    'lower rates for Charger Fault and Safety Cutoff reflect the rarity of hardware failures relative ' +
    'to communication and vehicle-side issues.'
  ),
  blankLine(),
  para([run('Table 3.2: Class Distribution in Synthetic OCPP Dataset', { bold: true, size: hp(11) })],
    { alignment: AlignmentType.CENTER, spacing: { after: 80 } }),
  makeTable(
    ['Class', 'Count', 'Percentage'],
    [
      ['Success',               '480', '40.0%'],
      ['Communication Timeout', '240', '20.0%'],
      ['Vehicle-Side Abort',    '216', '18.0%'],
      ['Charger Fault',         '144', '12.0%'],
      ['Safety Cutoff',         '120', '10.0%'],
      ['Total',                 '1200', '100.0%'],
    ],
    [50, 25, 25]
  ),
  blankLine(),
  bodyPara(
    'The 28 feature columns span four semantic categories. Vehicle and charger metadata includes ' +
    'manufacturer vendor codes and EV model identifiers as categorical variables, capturing ' +
    'make-specific failure tendencies. OCPP timing features — including boot notification latency, ' +
    'authorization round-trip time, transaction start and stop timestamps, and heartbeat intervals — ' +
    'provide temporal granularity on communication health throughout the session lifecycle.'
  ),
  bodyPara(
    'Energy and State of Charge (SOC) features capture the physical energy transfer: peak current (Amperes), ' +
    'peak voltage (Volts), total energy delivered (kWh), session duration (minutes), and SOC at session ' +
    'start and end. These signals encode the fundamental physics of the charging interaction and are ' +
    'particularly discriminative for distinguishing successful sessions from energy-delivery failures.'
  ),
  bodyPara(
    'Safety flag features reflect the hardware self-check sequence executed at session initiation: cable ' +
    'lock check, pre-charge voltage equalization, insulation resistance measurement, and contactor ' +
    'state verification. Failure in any of these checks is a strong predictor of Safety Cutoff events. ' +
    'Outcome signals include timeout count, total OCPP message count, encoded error code (a multi-value ' +
    'categorical capturing 15 distinct OCPP error types), and stop reason code.'
  ),
  bodyPara(
    'Three engineered features extend the raw OCPP signals. The soc_delta feature (SOC end minus SOC start) ' +
    'captures net energy transfer as experienced by the vehicle, providing a single discriminative signal ' +
    'that separates zero-transfer failures from successful sessions. The init_latency_total_s feature ' +
    'aggregates all initialization-phase OCPP round-trip times into a single latency metric, particularly ' +
    'discriminative for Communication Timeout classification. The energy_per_min feature (kWh divided by ' +
    'session minutes) captures charge rate efficiency, distinguishing nominal sessions from those ' +
    'prematurely terminated.'
  ),

  sectionHeading('3.3 Experiments / Training and Testing Procedure and Parameters'),
  bodyPara(
    'The dataset is partitioned using stratified 80/20 train-test split (random_state=42), yielding ' +
    '960 training samples and 240 test samples with class proportions preserved across both splits. ' +
    'Stratification is critical given the imbalanced class distribution — without it, minority classes ' +
    'such as Safety Cutoff (10%) risk under-representation in the test set.'
  ),
  bodyPara(
    'Label encoding is applied to four categorical columns (charger vendor, EV model, error code, and stop ' +
    'reason), converting string categories to integer codes compatible with scikit-learn\'s Random Forest ' +
    'implementation. No feature scaling is applied, as Random Forest\'s tree-based splits are scale-invariant ' +
    'by construction — unlike distance-based methods (k-NN, SVM) or gradient-based methods (neural networks) ' +
    'that require standardization.'
  ),
  bodyPara(
    'Cross-validation employs 5-fold StratifiedKFold on the full dataset, preserving class ratios in each ' +
    'fold. This provides a more conservative and statistically robust performance estimate than train-test ' +
    'splitting alone, detecting potential overfitting or high-variance behavior. The evaluation metric suite ' +
    'encompasses: overall accuracy, per-class precision/recall/F1-score (from sklearn classification_report), ' +
    'confusion matrix (normalized and unnormalized), feature importances (mean Gini impurity decrease across ' +
    'all trees), and SHAP values (TreeExplainer on the test set).'
  ),
  pageBreak()
];

// ─── CHAPTER 4 ────────────────────────────────────────────────────────────────
const confImgPath  = path.join(PLOTS, '03_confusion_matrix.png');
const featImgPath  = path.join(PLOTS, '05_feature_importance_rf.png');
const shapBarPath  = path.join(SHAP,  '07_shap_summary_bar.png');
const shapBeePath  = path.join(SHAP,  '09_shap_beeswarm_CommTimeout.png');

const chapter4 = [
  chapterHeading('CHAPTER 4: RESULTS AND DISCUSSIONS'),

  sectionHeading('4.1 Model Performance'),
  bodyPara(
    'The trained Random Forest classifier achieves 98.75% accuracy on the held-out test set (n=240), ' +
    'substantially exceeding the 95% target objective. Five-fold stratified cross-validation yields a ' +
    'mean accuracy of 98.44% ± 0.74%, confirming that this performance level is stable and not an ' +
    'artifact of a favorable random split. The tight standard deviation (±0.74%) indicates low variance ' +
    'across folds, characteristic of a well-regularized ensemble with sufficient training data.'
  ),
  bodyPara(
    'Table 4.1 presents the per-class classification report on the 240-sample test set. The model achieves ' +
    'perfect precision and recall for three of five classes (Success, Communication Timeout, Safety Cutoff), ' +
    'with near-perfect scores for the remaining two. The macro-average F1-score of 0.98 confirms balanced ' +
    'performance across all classes, not merely on the majority class.'
  ),
  blankLine(),
  para([run('Table 4.1: Classification Report on Test Set (n=240)', { bold: true, size: hp(11) })],
    { alignment: AlignmentType.CENTER, spacing: { after: 80 } }),
  makeTable(
    ['Class', 'Precision', 'Recall', 'F1-Score', 'Support'],
    [
      ['Success',               '1.00', '1.00', '1.00', '96'],
      ['Communication Timeout', '1.00', '1.00', '1.00', '48'],
      ['Vehicle-Side Abort',    '0.93', '1.00', '0.97', '43'],
      ['Charger Fault',         '1.00', '0.90', '0.95', '29'],
      ['Safety Cutoff',         '1.00', '1.00', '1.00', '24'],
      ['Macro Average',         '0.99', '0.98', '0.98', '240'],
    ],
    [30, 15, 15, 15, 15]
  ),
  blankLine(),
  bodyPara(
    'The confusion matrix (Figure 4.1) provides spatial visualization of classification errors. The model ' +
    'is near-perfect on Success, Communication Timeout, and Safety Cutoff — failure modes with distinct, ' +
    'non-overlapping OCPP signatures. The Charger Fault recall of 0.90 reveals occasional confusion with ' +
    'Vehicle-Side Abort: both classes can present with zero or near-zero current delivery, with the ' +
    'distinguishing signal being the specific error code combination and safety flag sequence. This confusion ' +
    'represents the sole classification weakness and is physically interpretable — exactly the type of edge ' +
    'case where SHAP explanations add greatest diagnostic value for human review.'
  ),
  blankLine(),
  ...embedImage(confImgPath, 320, 299,
    'Figure 4.1: Confusion Matrix on Test Set (n=240) — Rows: actual class, Columns: predicted class'),
  blankLine(),

  sectionHeading('4.2 Feature Importance Analysis'),
  bodyPara(
    'Random Forest Gini-based feature importance (mean decrease in impurity across all splits and trees) ' +
    'ranks peak_current_A as the single most discriminative feature with an importance score of 0.135, ' +
    'reflecting that current delivery is the primary differentiator between successful energy transfer ' +
    'and multiple failure modes. Table 4.2 lists the top 10 features with their normalized importance scores.'
  ),
  blankLine(),
  para([run('Table 4.2: Top-10 Random Forest Feature Importances', { bold: true, size: hp(11) })],
    { alignment: AlignmentType.CENTER, spacing: { after: 80 } }),
  makeTable(
    ['Rank', 'Feature', 'Importance Score'],
    [
      ['1',  'peak_current_A',         '0.135'],
      ['2',  'timeout_count',          '0.091'],
      ['3',  'peak_voltage_V',         '0.080'],
      ['4',  'error_code_enc',         '0.077'],
      ['5',  'meter_value_count',      '0.076'],
      ['6',  'session_duration_min',   '0.072'],
      ['7',  'init_latency_total_s',   '0.067'],
      ['8',  'stop_reason_enc',        '0.064'],
      ['9',  'soc_delta',              '0.058'],
      ['10', 'energy_delivered_kwh',   '0.042'],
    ],
    [10, 50, 40]
  ),
  blankLine(),
  bodyPara(
    'Crucially, two of the three engineered features — init_latency_total_s (rank 7, 0.067) and soc_delta ' +
    '(rank 9, 0.058) — appear in the top 10, validating the feature engineering design choices. ' +
    'init_latency_total_s aggregates multiple OCPP handshake timings into a single latency metric that ' +
    'concentrates Communication Timeout discriminability. soc_delta provides a concise energy-delivery ' +
    'summary that separates zero-transfer failure classes from successful sessions. The third engineered ' +
    'feature, energy_per_min, contributes to features ranked 11–15.'
  ),
  blankLine(),
  ...embedImage(featImgPath, 480, 317,
    'Figure 4.2: Random Forest Feature Importance (Top Features) — Normalized Gini impurity decrease'),
  blankLine(),

  sectionHeading('4.3 SHAP Explainability Results'),
  bodyPara(
    'Figure 4.3 presents the SHAP global feature importance — mean absolute SHAP value across all test ' +
    'predictions and classes — computed by TreeExplainer. The SHAP ranking broadly aligns with the ' +
    'RF Gini importance ranking, confirming consistency between the two importance measures. However, ' +
    'subtle differences emerge: features that rank lower by Gini importance (e.g., session_duration_min) ' +
    'show higher mean SHAP contributions for specific failure classes, indicating that their local ' +
    'explanatory power for minority classes is underweighted by the global Gini metric which averages ' +
    'across all split nodes.'
  ),
  blankLine(),
  ...embedImage(shapBarPath, 320, 391,
    'Figure 4.3: SHAP Global Feature Importance (Mean |SHAP| Across All Classes) — TreeExplainer output'),
  blankLine(),
  bodyPara(
    'This divergence between Gini and SHAP importance has practical implications for model auditing: ' +
    'a feature that appears unimportant globally may be decisive for a specific failure class. For ' +
    'safety-critical EV diagnostics, class-specific SHAP analysis is therefore essential to identify ' +
    'all decision-relevant signals, not just those important on average.'
  ),
  blankLine(),
  ...embedImage(shapBeePath, 480, 398,
    'Figure 4.4: SHAP Beeswarm — Communication Timeout Class. Each point = one test prediction; color = feature value'),
  blankLine(),
  bodyPara(
    'Figure 4.4 shows the per-class SHAP beeswarm for the Communication Timeout failure mode. Each dot ' +
    'represents one test prediction; horizontal position encodes the SHAP value (positive = pushes toward ' +
    'Comm-Timeout classification); color encodes feature value (blue = low, red = high). The beeswarm ' +
    'reveals clear directional effects: high timeout_count (red) strongly pushes toward Comm-Timeout ' +
    'classification, while high peak_current_A (red) pushes strongly away — because high current indicates ' +
    'successful energy delivery, which is incompatible with a communication failure. The init_latency_total_s ' +
    'feature shows that high initialization latency (red) is positively associated with Comm-Timeout, ' +
    'consistent with the physical mechanism of delayed handshake leading to session timeout.'
  ),

  sectionHeading('4.4 Ethical AI Implementation'),
  subSectionHeading('ART Framework Application'),
  bodyPara(
    'Accountability is implemented through model versioning with SHA-256 checksums, prediction lineage ' +
    'logging linking each diagnosis to its SHAP explanation and input features, and a structured audit ' +
    'trail maintaining timestamps, operator IDs, and override decisions for all human-reviewed predictions. ' +
    'Reliability is demonstrated by the 98.75% test accuracy and ±0.74% CV standard deviation — quantified ' +
    'performance bounds that can be cited in system documentation and regulatory submissions. Transparency ' +
    'is operationalized through SHAP waterfall charts at the individual prediction level, providing ' +
    'technicians with human-readable feature-contribution breakdowns before they act on any diagnosis.'
  ),

  subSectionHeading('AI Governance Four-Pillar Structure'),
  bodyPara(
    'The governance architecture comprises four pillars. Policy compliance maps the system to EU AI Act [5] ' +
    'requirements for high-risk AI systems (accuracy thresholds, documentation, conformity assessment) and ' +
    'GDPR Article 22 [6] explainability obligations. Risk management implements a confidence threshold system: ' +
    'predictions with maximum class probability below 0.55 are automatically flagged for mandatory human ' +
    'review, preventing the model from autonomously acting on borderline cases. The 0.45–0.55 probability ' +
    'band triggers a "human-in-the-loop" review workflow, halting automated maintenance dispatch until ' +
    'a qualified technician confirms or overrides the classification. Quarterly model auditing procedures ' +
    'prescribe performance re-evaluation against evolving fleet data, drift detection, and re-training ' +
    'triggers. Human-in-the-loop integration is enforced at the dashboard level through override controls ' +
    'and audit logging.'
  ),

  subSectionHeading('Fairness Analysis'),
  bodyPara(
    'A parallel fairness study on the UCI Adult Income dataset demonstrates the Demographic Parity ' +
    'disparity-detection methodology applicable under EU AI Act compliance requirements. A Random Forest ' +
    'classifier trained on the Adult dataset achieves approximately 85% accuracy, but the fairness audit ' +
    'reveals that the model\'s positive prediction rate differs by approximately 19 percentage points between ' +
    'male and female subgroups — a Demographic Parity violation that would require mitigation under ' +
    'algorithmic fairness mandates. This parallel study establishes the organizational competency to ' +
    'conduct bias audits on the EV diagnostic system as demographic data becomes available from charging ' +
    'network operators.'
  ),

  sectionHeading('4.5 Live Dashboard'),
  bodyPara(
    'The complete system is deployed as an interactive Streamlit dashboard [12] comprising five sections. ' +
    'The Overview section presents system architecture, performance metrics, and methodology summary. ' +
    'The Dataset Explorer provides interactive class distribution visualization and feature correlation ' +
    'heatmaps. The Live Prediction section accepts manual OCPP session parameter input and returns ' +
    'sub-second failure classification with a real-time SHAP waterfall visualization. The Model Insights ' +
    'section exposes the full classification report, confusion matrix, feature importance rankings, and ' +
    'SHAP beeswarm plots. The Ethics & Governance section documents the ART framework implementation, ' +
    'AI governance pillars, and fairness analysis results, providing regulatory documentation accessible ' +
    'directly from the diagnostic tool.'
  ),
  pageBreak()
];

// ─── CHAPTER 5 ────────────────────────────────────────────────────────────────
const chapter5 = [
  chapterHeading('CHAPTER 5: CONCLUSION'),

  sectionHeading('5.1 Summary and Key Contributions'),
  bodyPara(
    'This project has successfully demonstrated an end-to-end explainable AI system for EV charging ' +
    'failure diagnosis. The four key contributions are: (1) A multi-class Random Forest classifier ' +
    'trained on 1,200 synthetic OCPP sessions achieving 98.75% test accuracy — substantially exceeding ' +
    'the 95% project objective — with 5-fold cross-validation confirming stability (98.44% ± 0.74%). ' +
    '(2) SHAP TreeExplainer integration providing per-prediction explanations at the individual session ' +
    'level, enabling technician-interpretable failure diagnoses through waterfall charts, global summary ' +
    'bars, and per-class beeswarm visualizations. (3) Systematic embedding of the ART framework and a ' +
    'four-pillar AI governance structure (Policy, Risk Management, Auditing, Human-in-the-Loop) with ' +
    'measurable compliance criteria for EU AI Act and GDPR Article 22 requirements. (4) A live ' +
    'interactive Streamlit dashboard enabling real-time demonstration, technician-facing diagnosis, and ' +
    'governance documentation in a single deployable interface.'
  ),
  bodyPara(
    'The system validates the thesis that explainability and high classification accuracy are mutually ' +
    'achievable in tabular EV diagnostics. The SHAP analysis further demonstrates that feature engineering ' +
    '(soc_delta, init_latency_total_s) yields measurably discriminative signals, with engineered features ' +
    'appearing in the top-10 both by Gini importance and by SHAP contribution.'
  ),

  sectionHeading('5.2 Limitations'),
  bodyPara(
    'Three limitations constrain the generalizability of current results. The synthetic data foundation ' +
    'means real-world OCPP log validation has not been performed — field data may exhibit distribution ' +
    'shifts, missing value patterns, and multi-charger correlations not captured by the synthetic ' +
    'generator. The five failure classes represent a simplified taxonomy; real EV charging networks ' +
    'exhibit more granular failure subtypes (e.g., distinctions between EVSE contactor failure and ' +
    'connector locking failure within Charger Fault). The single-model approach leaves open the ' +
    'possibility that Charger Fault recall could be improved through model diversity — ensemble ' +
    'combinations of Random Forest with gradient-boosted trees may better discriminate the ' +
    'Charger Fault/Vehicle-Side Abort boundary case.'
  ),

  sectionHeading('5.3 Future Work'),
  bodyPara(
    'Four directions for future investigation are identified. First, real-world OCPP log validation ' +
    'with a production charging network operator would test model generalizability and identify ' +
    'distribution gaps requiring domain adaptation. Second, deep tabular models (TabNet, ' +
    'FT-Transformer) offer an interesting comparison baseline: while they require more data and ' +
    'hyperparameter tuning, they may capture higher-order feature interactions and could be evaluated ' +
    'with SHAP via DeepExplainer. Third, a continuous learning loop incorporating technician feedback ' +
    '— where confirmed or overridden predictions are used to periodically retrain the model — would ' +
    'enable adaptive improvement over the deployment lifetime. Fourth, extension of the diagnostic ' +
    'framework to AC Level 2 charging stations and battery swap infrastructure would broaden ' +
    'applicability across the full EV energy delivery ecosystem.'
  ),
  pageBreak()
];

// ─── REFERENCES ───────────────────────────────────────────────────────────────
const refData = [
  ['[1]',  'L. Breiman, "Random forests," Machine Learning, vol. 45, no. 1, pp. 5–32, 2001.'],
  ['[2]',  'S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in Advances in Neural Information Processing Systems, 2017, pp. 4765–4774.'],
  ['[3]',  'S. M. Lundberg et al., "From local explanations to global understanding with explainable AI for trees," Nature Machine Intelligence, vol. 2, no. 1, pp. 56–67, 2020.'],
  ['[4]',  'Open Charge Alliance, "OCPP 2.0.1 Specification," 2020. [Online]. Available: https://www.openchargealliance.org/'],
  ['[5]',  'European Commission, "Regulation (EU) 2024/1689 (Artificial Intelligence Act)," Official Journal of the European Union, 2024.'],
  ['[6]',  'European Parliament, "General Data Protection Regulation (GDPR)," Regulation (EU) 2016/679, 2016.'],
  ['[7]',  'C. Dwork, M. Hardt, T. Pitassi, O. Reingold, and R. Zemel, "Fairness through awareness," in Proc. 3rd Innov. Theor. Comput. Sci. Conf., 2012, pp. 214–226.'],
  ['[8]',  'F. Pedregosa et al., "Scikit-learn: Machine learning in Python," J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.'],
  ['[9]',  'M. T. Ribeiro, S. Singh, and C. Guestrin, "\'Why should I trust you?\': Explaining the predictions of any classifier," in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov. Data Min., 2016, pp. 1135–1144.'],
  ['[10]', 'A. Barredo Arrieta et al., "Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI," Information Fusion, vol. 58, pp. 82–115, 2020.'],
  ['[11]', 'A. Adadi and M. Berrada, "Peeking inside the black-box: A survey on Explainable Artificial Intelligence (XAI)," IEEE Access, vol. 6, pp. 52138–52160, 2018.'],
  ['[12]', 'Streamlit Inc., "Streamlit Documentation," 2024. [Online]. Available: https://docs.streamlit.io/'],
];

const referencesSection = [
  chapterHeading('REFERENCES'),
  blankLine(),
  ...refData.map(([num, text]) =>
    new Paragraph({
      children: [
        run(num + '  ', { bold: true, size: hp(11) }),
        run(text, { size: hp(11) })
      ],
      spacing: { after: 120 },
      indent: { left: 360, hanging: 360 }
    })
  )
];

// ─── ASSEMBLE DOCUMENT ────────────────────────────────────────────────────────
const allChildren = [
  ...titlePage,
  ...tocPage,
  ...lofPage,
  ...lotPage,
  ...abbrPage,
  ...abstractPage,
  ...chapter1,
  ...chapter2,
  ...chapter3,
  ...chapter4,
  ...chapter5,
  ...referencesSection,
];

const doc = new Document({
  creator: 'Aryan Sharma',
  title: 'EV Charging Failure Diagnosis using Explainable AI',
  subject: 'M.Tech Project Report — SIT Pune',
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    children: allChildren
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync(OUTPUT, buffer);
  const kb = Math.round(buffer.length / 1024);
  console.log(`SUCCESS: ${OUTPUT}`);
  console.log(`File size: ${kb} KB (${buffer.length} bytes)`);
}).catch(err => {
  console.error('ERROR:', err.message);
  process.exit(1);
});
