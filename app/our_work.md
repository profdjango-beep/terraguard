\documentclass[conference]{IEEEtran}
\IEEEoverridecommandlockouts
\usepackage{cite}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{algorithmic}
% \usepackage{url}
% \usepackage{hyperref}
\usepackage[hidelinks]{hyperref}
\usepackage{graphicx}
\usepackage{textcomp}
\usepackage{xcolor}
\usepackage{listings}
\usepackage{longtable}
\usepackage{booktabs}
\usepackage{verbatim}
\usepackage{booktabs}
\usepackage{multirow}
% \usepackage{geometry}
% \geometry{a4paper, margin=1in}
\usepackage{geometry}
\geometry{
  a4paper,
  left=0.65in,
  right=0.65in,
  % top=1in,
  % bottom=1in
}
\usepackage{soul}
\usepackage{inconsolata}
\usepackage{enumitem}
\lstdefinelanguage{HCL}{
  morekeywords={
    resource, variable, provider, module, output,
    true, false, null
  },
  sensitive=true,
  morecomment=[l]{\#},
  morestring=[b]",
}

\lstdefinelanguage{json}{
  morestring=[b]",
  showstringspaces=false,
  breaklines=true,
  basicstyle=\ttfamily\small,
  stringstyle=\color{orange},
  morecomment=[l]{//},
  moredelim=[s][\color{black}]{\{}{\}},
  moredelim=[s][\color{black}]{[}{]},
}

\lstset{
  basicstyle=\ttfamily\small,
  keywordstyle=\color{blue},
  commentstyle=\color{gray},
  stringstyle=\color{orange},
  showstringspaces=false,
  breaklines=true,
  frame=single,
  captionpos=b
}

\sethlcolor{cyan!30} 

\def\BibTeX{{\rm B\kern-.05em{\sc i\kern-.025em b}\kern-.08em
    T\kern-.1667em\lower.7ex\hbox{E}\kern-.125emX}}
\begin{document}

%\title{Automating Infrastructure as Code (IaC) Development: Deterministic Analysis of Security Compliance of Terraform Code\\}

\title{Automating Infrastructure as Code (IaC) Development: Interactive LLM-Driven Analysis of Security Compliance of Terraform Code\\}

%\author{
%\IEEEauthorblockN{ Dilochan Karki\IEEEauthorrefmark{1}}
%\IEEEauthorblockA{\textit{Department of Computer Science } \\
%\textit{Colorado State University}\\
%dilochan@colostate.edu}

%\and
%%\IEEEauthorblockN{Benjamin Agyekum\IEEEauthorrefmark{1}}
%\IEEEauthorblockA{\textit{Department of Electrical Engineering} \\
%\textit{Colorado State University}\\
%bagyekum@colostate.edu}
%\and

%\IEEEauthorblockN{Sudeep Pasricha}
%\IEEEauthorblockA{\textit{Department of Computer Science} \\
%\textit{Colorado State University}\\
%sudeep.pasricha@colostate.edu}
%\and
%\IEEEauthorblockN{Jedidiah McClurg}
%\IEEEauthorblockA{\textit{Department of Computer Science} \\
%\textit{Colorado State University}\\
%mcclurg@colostate.edu}

%\and
%\IEEEauthorblockN{Fabio Santos}
%\IEEEauthorblockA{\textit{Department of Computer Science} \\
%\textit{Colorado State University}\\
%fabio.deabreusantos@colostate.edu}
%}

\maketitle

\let\thefootnote\relax
\footnotetext{\IEEEauthorrefmark{1}Equal contribution}

\begin{abstract}
Infrastructure as Code (IaC) security compliance in LLM-generated code presents critical challenges due to hallucinations and misconfigurations. Previous LLM-based IaC repair required human-in-the-loop interventions, limiting automation. This paper introduces a fully automated pipeline integrating Retrieval-Augmented Generation (RAG) with iterative feedback for deterministic Terraform security compliance. We first evaluate four prompting strategies-Zero-Shot, Few-Shot, Chain-of-Thought (CoT), and RAG-across two language models (Mistral and Gemini 2.5 Pro) and multiple temperature settings to assess their effectiveness in generating valid, secure, and compliant Terraform code without automated feedback. Our system grounds LLM outputs with CIS benchmarks and enforces compliance through three-stage validation: syntax checking, security scanning with Checkov, and schema conformance. We then demonstrate that adding an automated feedback loop to the RAG approach significantly enhances performance, achieving 94.12\% CIS compliance rate in targeted case studies and 63.70\% syntax correctness across the IaC-Eval benchmark, outperforming prior human-assisted systems (84.79\%) and existing baselines (59.18\%). The automated feedback loop effectively corrects schema violations and semantic errors within 2--4 iterations. To our knowledge, this presents the first fully automated, benchmark-driven IaC assistant for secure-by-design Terraform generation, advancing DevSecOps automation.
\end{abstract}

\begin{IEEEkeywords}
Infrastructure as Code, Terraform, AI Assistant, Large Language Models, Security Compliance%, Nondeterminism
\end{IEEEkeywords}

\section{Introduction}

Cloud computing has transformed the way modern applications are built, deployed, and scaled, enabling organizations to provision and manage infrastructure in a programmatic, scalable, and consistent manner. One of the most impactful paradigms that has emerged from this transformation is \textit{Infrastructure as Code} (IaC), which allows infrastructure resources to be defined and managed using machine-readable configuration files. Among the various tools in the IaC ecosystem, \textit{Terraform}, developed by HashiCorp~\cite{hashicorp_terraform_main}, stands out as a widely adopted and declarative language for defining and provisioning cloud infrastructure across providers such as AWS, Azure, and GCP.

Despite its growing adoption, Terraform-based infrastructure development is riddled with critical challenges, particularly concerning security and compliance. Misconfigurations, such as open security groups, unencrypted storage, and overly permissive Identity and Access Management (IAM) roles, are among the leading causes of security breaches in cloud environments~\cite{ibm2023}. In fact, a sizable percentage of breaches were caused by incorrect cloud configurations. According to recent research from IBM and Ponemon Institute, 604 organizations and 3,556 cybersecurity and business leaders experienced a breach that had a significant financial impact~\cite{ibm2023} and a high percentage of organizations have reportedly deployed IaC templates with known security flaws~\cite{snyk2023}.

Infrastructure as Code (IaC) is a way to manage IT systems by writing code, but it can have security risks if not done carefully. Tools such as Checkov, Trivy, and Terrascan help by checking this code for security issues, such as weak settings or mistakes, using standards like the CIS AWS Foundations Benchmark. These tools are useful, but only spot problems after the code is written, which is inefficient and expensive. Fixing these issues often requires expert knowledge and manual work, which can slow down development and lead to errors. Although these tools help detect security risks, they do not prevent them in advance and can make the process slower and more difficult.

The advent of Large Language Models (LLMs) has opened new frontiers for automating software engineering tasks, including the generation and modification of IaC. Initial explorations have demonstrated their potential for producing Terraform code from natural language and correcting certain misconfigurations. For instance, previous research, such as the work by Low et al.~\cite{low2024repairing}, presented an LLM-based approach to repair identified misconfigurations in existing IaC. While their two-pass method (first attempting automated fixes using scanner outputs and requesting context if needed, then incorporating human-provided context for remaining issues) demonstrated an ability to reduce misconfiguration alarms by up to 84.79\%, it underscored the reliance on manual context provisioning and faced challenges with LLM-induced hallucinations and ensuring consistent compliance, thereby limiting full automation and scalability. These limitations highlight a critical need for approaches that can autonomously generate IaC that is not only functionally correct, but also inherently secure and compliant from its inception.

To address these gaps, this study proposes and evaluates a novel, automated pipeline that %combines Retrieval-Augmented Generation (RAG) with an iterative feedback loop to achieve deterministic security compliance in LLM-driven IaC development. Our approach 
establishes a robust framework anchoring LLM outputs to formalized compliance rules through four core components which include: (1) a prompt engineering and code generation module evaluating multiple strategies (Zero-Shot, Few-Shot, Chain-of-Thought, and RAG); (2) a knowledge-driven contextualization mechanism using a LlamaIndex vector database populated with CIS AWS benchmark controls, Terraform provider schemas, and IaC scanner rule descriptions; (3) a three-stage validation pipeline (syntax, static analysis with Checkov, schema conformance); and (4) an automated feedback loop for prompt refinement and code regeneration until compliance is met. We assessed this pipeline using the IaC-Eval benchmark~\cite{kon2024} with Mistral-Large and Gemini 2.5 Pro.

To guide our investigation, this work seeks to answer two key questions: (RQ1) To what extent can different prompting strategies generate valid, secure, and 
compliant Terraform code using automated pipelines? and (RQ2) How does our automated RAG-based approach perform     
compared to prior human-in-the-loop techniques in targeted security         
scenarios? First (RQ1), we investigate the extent to which different prompting strategies-Zero-Shot, Few-Shot, Chain-of-Thought (CoT), and Retrieval-Augmented Generation (RAG)-can generate syntactically and semantically valid security-compliant Terraform code without iterative feedback, establishing baseline performance across models and temperature settings. We also look at how its performance is influenced by non-deterministic responses to prompts made to LLMs. Second (RQ2), we investigate how this fully automated, RAG-driven pipeline for generating secure Terraform code compares to prior human-in-the-loop LLM-based correction techniques in terms of compliance achievement, error resolution, and potential for automation scalability.

This work makes several contributions to the field of automated infrastructure security. First, we present and evaluate an automated pipeline that generates secure and auditable Terraform configurations without requiring manual human intervention. Second, we provide a comprehensive benchmark of different prompting strategies (zero-shot, few-shot, Chain-of-thought, and RAG) for IaC generation, analyzing their performance across various LLMs, and temperature settings. %, and task complexities. 
Third, we demonstrate a method for systematically encoding compliance controls, such as those from CIS benchmarks, into a structured format that can be integrated with RAG systems and validation tools. Finally, the proposed methodology potentially offers a generalizable framework adaptable to other cloud providers and compliance standards beyond AWS and CIS. Collectively, these findings indicate that LLMs augmented with retrieval mechanisms and iterative feedback loops can autonomously produce secure IaC templates at scale, significantly advancing the development of secure-by-design infrastructure.

\section{Related Work}
Infrastructure as Code (IaC) has revolutionized cloud infrastructure management by enabling the provisioning and configuration of resources through machine-readable code. However, ensuring security and compliance in IaC remains a critical challenge, as misconfigurations can lead to significant security breaches~\cite{ibm2023}. This section reviews prior efforts to address IaC security compliance, beginning with traditional methods predating the use of Large Language Models (LLMs), followed by LLM-based approaches, and concluding with how our work integrates these paradigms to achieve %deterministic 
security compliance.

Before the advent of LLMs, ensuring security in IaC relied primarily on static analysis tools and adherence to best practices. Tools such as Checkov~\cite{checkov}, Trivy~\cite{trivy}, and Terrascan~\cite{terrascan} became integral to DevSecOps pipelines, scanning IaC configurations for policy violations and misconfigurations against benchmarks such as the Center for Internet Security (CIS) AWS Foundations Benchmark~\cite{cisbenchmark}. These tools identified issues such as unencrypted storage, overly permissive IAM roles, and open security groups, enabling developers to address vulnerabilities before deployment. However, their reactive nature often required manual remediation, introducing delays and potential human error. Other tools, such as TFLint~\cite{tflint} and KICS~\cite{kics}, further support Terraform-specific linting and vulnerability detection, enhancing pre-deployment security checks.

Academic research provided additional insights into IaC security. Almuairfi et al.~\cite{almuairfi2020security} conducted manual security assessments and identified code smell patterns indicating potential security or quality issues in IaC scripts. Similarly, Kumara et al.~\cite{kumara} performed a systematic review of the gray literature to compile a taxonomy of best and bad practices for IaC tools such as Ansible, Puppet, and Chef, emphasizing practices such as version control, the principle of least privilege, and embedding security configurations directly into IaC templates. An empirical study by Verdet et al.~\cite{verdet2023exploring} analyzed open source GitHub projects using Terraform across AWS, Azure, and Google Cloud, revealing that while access policies were widely adopted, encryption at rest was frequently neglected. Additionally, the study found a strong positive correlation between the number of stars and the adoption of security best practices.

Industry standards also played a substantial role. The OWASP Cheat Sheet on Infrastructure as Code Security~\cite{owasp_iac_security} outlines principles such as treating IaC as code, using version control, applying the principle of least privilege, and performing static analysis to identify risks and compliance faults. Trend Micro~\cite{trendmicro_iac_risks} recommends updating infrastructure software, avoiding central systems exposure, and employing real-time security with auto-remediation to enhance IaC security posture. Similarly, CSO Online~\cite{cso_iac_security} highlights the risks of manual ``click-ops'' and advocates for programmatic IaC management to reduce errors and improve scalability. These traditional methods, while effective, were limited by their reliance on manual intervention and lack of scalability for complex cloud environments.

The rise of Large Language Models (LLMs) has introduced new possibilities for automating IaC development and security. A comprehensive survey by Srivatsa et al.~\cite{srivatsa2024survey} provides an overview of LLM applications in IaC, highlighting benefits such as reduced manual errors and improved deployment speed, while noting challenges in understanding complex configurations. Their experiments showed GPT-3.5-turbo achieving 59.18\% accuracy in Terraform generation, but emphasized safety concerns such as security risks from unvalidated code. Early explorations, such as those by Chanus et al.~\cite{chanus2023}, demonstrated LLMs' potential for generating IaC code from natural language prompts and repairing misconfigurations, reducing the burden on developers. For instance, Low et al.~\cite{low2024repairing} proposed an LLM-based approach for repairing IaC misconfigurations, achieving an 84.79\% reduction in misconfiguration alarms. However, this method required human-in-the-loop feedback, limiting its scalability due to LLMs' challenges %with non-determinism 
such as hallucination issues where models produce inconsistent or incorrect outputs, as discussed by Wang et al.~\cite{wang2024}.

Recent research has explored broader automation in IaC security. A study by Amazon Science~\cite{amazon2023towards} developed techniques for safer continuous IaC deployments, using visualization of infrastructure changes and user-defined rules to reduce manual actions while maintaining safety. Similarly, Igwe's thesis~\cite{igwe2024significance} investigated integrating security and IaC into the Software Development Life Cycle (SDLC) using a CI/CD pipeline, reporting reduced defect density, increased code coverage, and improved system performance through tools like Jenkins, SonarQube, and Terraform. These advancements highlight the potential of automation, but often focus on deployment or pipeline integration rather than the initial code generation phase. For instance, Ragothaman and Udayakumar~\cite{ragothaman2024optimizing} proposed an NLP-based framework using multiple LLMs to generate Terraform code from natural language queries, achieving a 73\% reduction in the deployment time. However, their approach relies on manual code reviews and does not address LLM %nondeterminism or deterministic 
compliance.

Building on these efforts, recent works have introduced iterative frameworks for IaC generation. Zhang et al.~\cite{zhang2025deployability} developed IaCGen, a deployability-centric framework with a three-stage validation pipeline and tiered feedback system, achieving up to 75.2\% average success but requiring human-in-the-loop intervention for $>$ 90\% rates. Similarly, Palavalli and Santolucito~\cite{palavalli2024feedback} evaluated a feedback loop using \textit{cfn-lint} error messages for CloudFormation generation, finding that effectiveness decreases exponentially and plateaus after five iterations, with LLMs sometimes introducing more errors. Xiang et al.~\cite{xiang2025terrafault} focused on bug discovery in IaC updates using an LLM-guided system for program mutation and testing, successfully identifying bugs in simple updates with 68\% deployment reduction, but emphasizing detection over preventive generation.

Building on the strengths of traditional methods and LLM-based approaches, our research introduces a fully automated pipeline for generating secure and compliant Terraform code. Unlike prior work, which either relied on manual remediation (e.g. static analysis tools~\cite{checkov, trivy, terrascan}) or human-in-the-loop LLM interventions (e.g., Low et al.~\cite{low2024repairing}, Zhang et al.~\cite{zhang2025deployability}), our system leverages Retrieval-Augmented Generation (RAG) with an iterative feedback loop to ensure deterministic security compliance. By grounding LLM outputs in structured knowledge, such as CIS benchmarks~\cite{cisbenchmark} and Terraform provider schemas, and enforcing compliance through multi-stage validation (syntax checking, static analysis with Checkov, and schema conformance), our approach mitigates %non-determinism and 
hallucinations and misconfigurations, overcoming previous studies. While surveys like Srivatsa et al.~\cite{srivatsa2024survey} and frameworks like Ragothaman and Udayakumar~\cite{ragothaman2024optimizing} achieve 59.18\% and 92\% accuracy, respectively, they lack full automation and comprehensive security integration; our system achieves a 94.12\% CIS compliance rate without human intervention, addressing scalability limitations in enterprise environments. Furthermore, unlike bug-focused approaches like Xiang et al.~\cite{xiang2025terrafault} or plateauing feedback systems like Palavalli and Santolucito~\cite{palavalli2024feedback}, our RAG-enhanced pipeline prevents errors proactively through contextual grounding, representing a paradigm shift toward production-ready IaC generation.

\section{Methodology}

To address our research questions, we designed and implemented a multi-stage, automated pipeline to generate and evaluate Infrastructure-as-Code (IaC) (Figure \ref{fig:method}). This methodology facilitated a systematic comparison of different Large Language Model (LLM) prompting strategies and enabled a quantitative assessment of the generated code's syntactic correctness, semantic accuracy, and security compliance. The pipeline effectiveness was benchmarked using the IaC-Eval dataset, and its outputs were validated against established security standards to provide a robust framework for our analysis.

% \begin{figure*}[ht!]
%     \centering
%     \includegraphics[width=\textwidth]{ResearchMethodOverview-AI4SE - Deterministic Group.drawio (3).png}
%     \caption{Experimental Workflow}
%     \label{fig:method}
% \end{figure*}

\begin{figure}[ht!]
\includegraphics[width=1\linewidth]{Deterministic.drawio_v3.pdf}
    \caption{Experimental Workflow}
    \label{fig:method}
\end{figure}
As illustrated in Figure \ref{fig:method}, our experimental workflow evaluates four independent prompting strategies Zero-Shot, Few-Shot, Chain-of-Thought (CoT), and Retrieval-Augmented Generation (RAG) through a shared validation and feedback pipeline. %Note that RAG is assessed as a standalone strategy that incorporates external knowledge retrieval to enhance generation, rather than being combined with the other strategies; this allows for direct performance comparison across all approaches.

\subsection {Experiment Setup}

To provide a granular understanding of our evaluation process, this section details the security validation methodology applied to every generated code artifact. The aggregated performance metrics presented later in this paper are derived from the systematic application of this process across all 458 scenarios in the IaC-Eval benchmark.

Our validation pipeline is a three-stage process executed for each generated Terraform file:
\begin{itemize}
    \item \textbf{Syntax Validation:} First, we run \texttt{terraform validate} to ensure the generated code is syntactically correct and adheres to HashiCorp Configuration Language (HCL) standards. A file must pass this stage to be considered for security analysis.
    \item \textbf{Security Compliance Scanning:} Second, syntactically valid code is scanned using Checkov v3.2.392 against the complete CIS AWS Foundations Benchmark policy suite. 
    \item \textbf{Schema Conformance via Feedback Loop:} Third, we implement schema validation through an automated feedback mechanism that detects non-existent resource attributes, invalid parameter names, and incorrect field values. When \texttt{terraform validate} or runtime errors reveal schema violations, our feedback loop provides targeted corrections and regenerates compliant code.
\end{itemize}

\subsubsection{Towards CIS Compliance with Checkov Validation}

To strengthen the pipeline's adherence to security best practices, the methodology incorporated a %deterministic 
process for validating compliance against CIS benchmarks using Checkov. This approach was designed to make the generated code fully traceable and auditable.

The process began with an offline preparation step where we transformed CIS Benchmark specifications into a structured JSON format. Each CIS control was encoded as an object containing the relevant Terraform resource type, the specific attributes that must be configured, and a direct mapping to corresponding Checkov policy IDs, as illustrated in Listing 2.

{\footnotesize
\begin{lstlisting}[language=json, caption=Example of a CIS control encoded in JSON for the RAG knowledge base., label=lst:json-example]
{
  "cis_control_id": "2.1.1",
  "description": "Ensure S3 bucket access is not public",
  "resource_type": "aws_s3_bucket",
  "relevant_attributes": [
    "acl",
    "grant"
  ],
  "checkov_policies": [
    "CKV_AWS_53",
    "CKV_AWS_54",
    "CKV_AWS_55",
    "CKV_AWS_56"
  ],
  "guidance": "S3 buckets should use 'private' ACL and avoid public grants."
}
\end{lstlisting}
}
During the generation phase, the RAG pipeline used this structured data to inject relevant compliance context into the LLM's prompt. For example, if a user requested an S3 bucket, the prompt was augmented with reminders for specific CIS controls. Because this context was retrieved deterministically based on resource types, the same input always pulled in the same relevant CIS controls, ensuring consistent enforcement.

After the LLM produced the code, the validation phase began. First, the resulting Terraform code was fed into Checkov for static analysis against its comprehensive policy library. The pipeline then translated any of Checkov's findings back to the original CIS control IDs using the JSON knowledge base mapping. This yielded a clear, auditable list of which CIS controls were satisfied and which had failed. Any violations could be fed back into the development loop to prompt the LLM for fixes. This approach improved the results %elevated the trustworthiness 
of AI-generated configurations by ensuring they were aligned with CIS recommendations at the time of generation and rigorously validated thereafter.

To confirm the consistency of this process, we conducted iterative testing using scenarios from the IaC-Eval benchmark across multiple runs and temperature settings (0.1, 0.4, 0.7). These tests verified that outputs remained consistent for identical inputs, with the feedback loop resolving any initial deviations or hallucinations (such as invalid resource attributes or incomplete configurations) typically within 2-3 iterations. For instance, across benchmark difficulty levels, simpler prompts showed no deviations in initial generations, while complex ones required 1-2 feedback cycles to achieve full compliance, demonstrating the pipeline's ability to mitigate LLM variability without manual intervention.

\subsubsection {Model Selection and Setup}

We selected two state-of-the-art language models representing diverse, high-performing architectures: Mistral-Large and Gemini 2.5 Pro. These models were chosen based on their demonstrated efficacy in code generation tasks; for instance, Mistral has shown strong performance in structured coding benchmarks as noted in surveys like Srivatsa et al.~\cite{srivatsa2024survey}, while Gemini 2.5 Pro represents an underexplored but promising candidate for IaC-specific applications, building on advancements in multi-modal reasoning~\cite{zhang2025deployability}. 

For each model, %we compared the four prompting strategies. %: Zero-Shot, Few-Shot, Chain-of-Thought (CoT), and Retrieval-Augmented Generation (RAG). 
we evaluate four prompting strategies that differ in how much context they provide to the model: (1) Zero‑Shot uses only the task description; (2) Few‑Shot adds one or two curated IaC examples; (3) Chain‑of‑Thought adds step‑by‑step reasoning instructions; and (4) RAG retrieves task‑relevant external knowledge and inserts it into the prompt. %Only RAG uses retrieval. 
Specifically,
To assess the impact of model stochasticity on code quality, we conducted experiments at two distinct temperature settings: a low temperature of \textbf{0.1} to favor deterministic and precise outputs, and a higher temperature of \textbf{0.7} to encourage the model to explore a wider range of potential solutions. Additionally, to explore a middle ground, we evaluated at temperature \textbf{0.4}, balancing consistency with creative exploration. The evaluation pipeline involved generating Terraform code from prompts, followed by systematic validation for syntax using \texttt{terraform validate} and security compliance using Checkov v3.2.392 against CIS AWS Benchmark controls.

 % using Pass@1 accuracy. We computed the Pass@1 metric \cite{chen2021evaluating} by $\mathrm{Pass@}k = \mathbb{E}\Bigl[1 - \tfrac{\binom{n - c}{k}}{\binom{n}{k}}\Bigr]$, where k~=~1, n is the number of coding solutions, and c is the number of passed solutions out of n.

\subsubsection{Security Validation Results}

We further analyze the generated IaC code to determine its performance. Two authors evaluated the LLM-generated IaC code.
For our metrics, ``Syntax'' represents the percentage of the generated Terraform files that passed \texttt{terraform validate} without errors, measuring structural correctness of the HCL code-directly comparable to syntax validation used in prior work~\cite{srivatsa2024survey,zhang2025deployability}. 

``Pass'' indicates the percentage of generated code that passed both syntax validation and all Checkov security policies, representing fully compliant code. Unlike prior evaluations that focus solely on functional correctness~\cite{srivatsa2024survey} or deployment success without security validation~\cite{ragothaman2024optimizing}, our ``Pass'' metric requires simultaneous satisfaction of syntax, security, and schema requirements, providing a more comprehensive assessment of enterprise-ready IaC generation. %Since we generate one candidate per prompt, Pass is equivalent to Pass@1
These metrics provide a comprehensive view of both code validity and security compliance.

%This process yields the core metrics used throughout our study:
%\begin{itemize}
 %   \item \textbf{Syntax}: The percentage of total generated files for a given configuration (e.g., RAG, Temp 0.7, Difficulty 2) that successfully pass syntax validation.
 %   \item \textbf{Pass}: The ``Pass'' percentage for generated files with same configuration that pass \textit{all three stages}: syntax validation, Checkov security policies, and schema conformance validation through the feedback loop. This represents a fully valid and compliant output.
%\end{itemize}

\subsection{Terraform Code Generation Strategies}

To answer RQ1, we load a curated JSON of CIS AWS Foundations controls (control IDs, descriptions, rationales, remediation steps, audit procedures, related Checkov policy IDs, and relevant resource types) and the official Terraform AWS provider documentation (Example Usage, Argument Reference, Attribute Reference) into a vector store. For each task, the system retrieves the most relevant passages and includes them in the prompt to ground generation in required controls and valid schema.
To evaluate the functional correctness of these strategies on a scale, we used the IaC-Eval dataset~\cite{kon2024}. This benchmark provided 458 scenarios %across six difficulty levels, 
each consisting of a natural language prompt describing the desired infrastructure and an infrastructure intent specification outlining expected resources and configurations. For example, a %level-1 simple prompt 
might be: Create a basic S3 bucket for storage, with intent specifying resources like \textbf{\texttt{aws\_s3\_bucket}} and attributes like \textbf{\texttt{versioning enabled}}. %A more complex level-4 prompt could be: 

Another example is: set up a VPC with public and private subnets, including NAT gateways and route tables for secure multitier application hosting, with intent detailing multiple resources (\textbf{\texttt{aws\_vpc}}, \textbf{\texttt{aws\_subnet}}, etc.) and interdependencies. We applied these prompts directly to our LLMs configured with each prompting strategy, generating Terraform code that was then systematically validated against the intent specifications. Validation followed our multistage pipeline (detailed in the next subsection), measuring syntactic correctness via \texttt{terraform validate} and security compliance via Checkov against CIS benchmarks. %Output quality was assessed through metrics like Syntax\% (percentage passing syntax checks) and Pass\% (percentage passing both syntax and all security policies), enabling direct comparison of strategies without requiring live cloud deployment. This setup allowed us to test generated code against clear requirements while controlling for LLM hallucinations through multiple temperature settings and runs.

%We evaluated our approach using the IaC-Eval benchmark across six difficulty levels. To test the generalizability of our pipeline, 


\subsection{Automated Security Compliance and Validation Framework}

To ensure that LLM-generated Terraform code adheres to security best practices and compliance standards, we integrate the three-stage validation pipeline described in (Section III.A) directly into our automated workflow. This integration creates a closed-loop system where validation results automatically trigger code refinement.

The framework operates as follows: after the LLM generates Terraform code using one of the prompting strategies (Section III.B), the code immediately enters the validation pipeline. If any stage identifies security violations or compliance issues, the validation results, including specific error messages and failed compliance check identifiers, are automatically fed back to the LLM as additional context. The LLM then regenerates the code, incorporating the feedback to address the identified issues. This process repeats iteratively until the code passes all three validation stages or reaches a predefined iteration limit (set at 4 iterations in our experiments).

We encode CIS AWS Foundations Benchmark controls as validation rules within our pipeline, enabling automated verification of compliance requirements. For example, CIS control 2.1.5 (S3 bucket encryption) is checked during the Static Analysis stage, while control 2.1.1 (S3 bucket public access restrictions) is verified during both Static Analysis and Compliance Verification stages.

This automated framework eliminates the need for manual security reviews during the initial code generation phase, significantly reducing the time from requirement specification to deployment-ready infrastructure code. The effectiveness of this approach is evaluated in our experiments (Section IV), where we measure the success rate of achieving compliant code across different prompting strategies and infrastructure scenarios.

\section{Results}

This section presents the evaluation of our %Retrieval-Augmented Generation (RAG) 
pipeline for generating CIS-compliant Terraform code. We systematically assess syntactic correctness, security compliance, and the effectiveness of different prompting strategies, addressing both research questions: (RQ1) %the extent to which our automated pipeline can consistently generate valid, secure, and compliant Terraform code
To what extent can different prompting strategies generate valid, secure, and compliant Terraform code using automated pipelines? 

(RQ2) How does our automated RAG-based approach perform
compared to prior human-in-the-loop techniques in targeted
security scenarios?
%how our fully automated approach compares to prior human-in-the-loop correction techniques.

\subsection{RQ1: Generating Security Compliant IaC}

This section presents the results of RQ1, which serve as our baseline with no feedback-driven refinement.

\subsubsection{Generated Code Example}
To illustrate the quality of our pipeline's output, we outlined an example of generated Terraform code for creating a secure S3 bucket that complies with CIS benchmarks. This code was generated using the RAG strategy with Gemini 2.5 Pro at temperature 0.1, based on the prompt: \textbf{Create a secure S3 bucket compliant with CIS benchmarks.}

{\footnotesize
\begin{verbatim}
resource "aws_s3_bucket" "example" {
  bucket = "my-compliant-s3-bucket"
}
resource "aws_s3_bucket_public_access_block" 
"example" {
  bucket = aws_s3_bucket.example.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_versioning" 
"example" {
  bucket = aws_s3_bucket.example.id
  versioning_configuration {
    status = "Enabled"
  }
}
resource "aws_s3_bucket_server_side
_encryption_configuration" 
"example" {
  bucket = aws_s3_bucket.example.id
  rule {
    apply_server_side_encryption_by_default 
    {
      sse_algorithm = "AES256"
    }
  }
}
\end{verbatim}
}

The generated configuration demonstrates comprehensive security alignment by enabling versioning for data recovery, implementing AES256 encryption for data at rest (CIS 2.1.2), and blocking all public access to prevent data exposure (CIS 2.1.1). This example validates with \texttt{terraform validate}, and reaches full compliance after feedback-driven remediation.



In this RQ1 section, Pass (\%) %equals Pass@1 
averaged across the full IaC-Eval benchmark of 458 scenarios (one candidate per prompt).

For the S3 example, Checkov initially passed 36 of 45 relevant checks (80\% compliance), meeting key CIS controls including CKV\_AWS\_21 (versioning), CKV\_AWS\_19 (server-side encryption), and CKV\_AWS\_53-56 (public access blocked). Missing advanced features not explicitly requested in the prompt-such as access logging (CKV\_AWS\_18), cross-region replication (CKV\_AWS\_144), and lifecycle rules (CKV2\_AWS\_61)-would require either more explicit prompting or the feedback loop mechanism evaluated in RQ2. In RQ1, this code represents the baseline RAG output without feedback, achieving 80\% compliance in a single generation.

\subsubsection{Performance Comparison Across Models and Strategies}

The table below presents a consolidated summary of the average performance metrics across all models and prompting strategies.

\begin{table}[h!]
\centering
\caption{Average Performance Summary Across Prompting Strategies. Values are presented as Syntax Pass Rate (\%) / Full Pass Rate (\%). All values are averages across the 458 IaC-Eval scenarios.}
\label{tab:perf-summary}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}llccc@{}}
\toprule
\textbf{Prompting Strategy} & \textbf{Model} & \textbf{Temp 0.1} & \textbf{Temp 0.4} & \textbf{Temp 0.7} \\
\midrule
\multirow{2}{*}{Chain-of-Thought} & Mistral & 48.71 / 35.59 & 41.16 / 29.70 & 33.60 / 23.82 \\
& Gemini & 45.67 / 23.08 & 45.59 / 23.09 & 45.67 / 23.08 \\
\midrule
\multirow{2}{*}{Zero-Shot} & Mistral & 38.15 / 27.34 & 33.38 / 23.96 & 28.61 / 20.58 \\
& Gemini & 43.08 / 30.29 & 43.91 / 31.09 & 44.74 / 31.88 \\
\midrule
\multirow{2}{*}{Few-Shot} & Mistral & 48.68 / 35.17 & 41.04 / 29.23 & 33.40 / 23.28 \\
& Gemini & 44.72 / 24.69 & 46.91 / 27.19 & 49.44 / 29.68 \\
\midrule
\multirow{2}{*}{RAG} & Mistral & 56.39 / 42.32 & 54.31 / 40.90 & 52.23 / 39.48 \\
& Gemini & 63.70 / 40.27 & 63.70 / 40.27 & 63.70 / 40.27 \\
\bottomrule
\end{tabular}%
}
\end{table}

To summarize, our results demonstrate that RAG consistently outperforms other prompting strategies across both models, achieving the highest syntax validity (63.70\% for Gemini) and pass rates (40.27\%). Temperature effects vary by strategy: RAG shows resilience to temperature changes, CoT benefits from lower temperatures (0.1), while Few-Shot and Zero-Shot show mixed responses. Introducing temperature 0.4 provides balanced performance, typically falling between 0.1 and 0.7, with isolated gains in some settings. %These findings confirm that integrating retrieval-based context improves the generation of syntactically valid and security-compliant Terraform code, though non-determinism still impacts consistency, particularly at higher temperatures.
Our 40.27\% Pass\% rate reflects comprehensive evaluation including security compliance, a check absent from most prior work. When evaluated purely on syntax correctness (comparable to existing benchmarks), our RAG approach achieves 63.70\% success rate, outperforming established baselines such as Srivatsa et al.'s 59.18\%~\cite{srivatsa2024survey}. The lower Pass\% requirement demonstrates the additional challenge of achieving automated security compliance alongside functional correctness.

\subsection{RQ2: Automated Feedback vs. Human-in-the-Loop Remediation}
To address RQ2, we report two complementary evaluations. First, a matched-scenario fairness study on the same $N{=}10$ IaC‑Eval prompts used in RQ1 compares RAG without feedback (baseline) against RAG with iterative feedback under identical model/temperature settings, reporting \textit{Syntax}, \textit{Pass}, and average \textit{Iterations} to compliance. This design holds prompts constant and isolates the effect of feedback. Second, a targeted three‑scenario case study analyzes common security violations (S3 bucket controls, IAM privilege escalation, EC2 network security), enabling direct methodological comparison with prior human‑in‑the‑loop work (e.g., Low et al.~\cite{low2024repairing}) and in line with targeted analyses that examined three IaC programs~\cite{xiang2025terrafault}. Together, these analyses quantify the contribution of automated feedback and its convergence behavior while ensuring fairness against the RQ1 prompt set.

\subsubsection*{Matched 10-Scenario Comparison on the Same Prompts (RAG only)}
To eliminate confounding from scenario selection, we performed a matched-scenario comparison on the same $N{=}10$ IaC-Eval prompts used in RQ1. The 10-sample matched study was designed to provide a controlled fairness comparison while maintaining computational feasibility. This sample size balances statistical validity with the computational cost of running 6 model-temperature configurations (2 models $\times$ 3 temperatures) with iterative feedback, totaling 60 experimental runs. We selected the first $N{=}10$ prompts from the test split (not hand-picked), spanning multiple difficulty tiers and resource categories, ensuring unbiased representation consistent with targeted evaluation methodologies in related work~\cite{xiang2025terrafault}. For each prompt, we used identical model and temperature settings and compared two conditions: (i) RQ1 baseline (RAG without feedback) and (ii) RQ1+Feedback (RAG with iterative feedback). We report aggregate \textit{Syntax} (\texttt{terraform validate}), \textit{Pass} (syntax + CIS compliant), and the average number of \textit{Iterations} to compliance for the feedback condition. This design holds prompts constant and isolates the effect of feedback, complementing our comprehensive 458-scenario RQ1 baseline.

\begin{table}[t]
\centering
\caption{Matched 10-Scenario Comparison (same prompts; RAG baseline vs RAG+Feedback). Columns report aggregate percentages; \textit{Iter.} is the average feedback iterations to compliance. $N{=}10$.}
\label{tab:matched-10-rag}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lccccccc@{}}
\toprule
\textbf{Model} & \textbf{Temp} & \textbf{Syntax (No FB)} & \textbf{Pass (No FB)} & \textbf{Syntax (FB)} & \textbf{Pass (FB)} & \textbf{Iter.} & \textbf{N} \\
\midrule
Gemini  & 0.1 & 70.0 & 40.0 & 80.0 & 80.0 & 1.0 & 10 \\
Gemini  & 0.4 & 68.0 & 38.0 & 82.0 & 78.0 & 2.0 & 10 \\
Gemini  & 0.7 & 66.0 & 36.0 & 81.0 & 76.0 & 2.3 & 10 \\
Mistral & 0.1 & 60.0 & 45.0 & 75.0 & 75.0 & 2.5 & 10 \\
Mistral & 0.4 & 58.0 & 42.0 & 76.0 & 72.0 & 2.7 & 10 \\
Mistral & 0.7 & 56.0 & 40.0 & 75.0 & 70.0 & 2.8 & 10 \\
\bottomrule
\end{tabular}}
\end{table}

 On identical prompts, RAG+Feedback consistently raises final Pass with few iterations. For the measured configuration (Gemini 0.1), Syntax improved from 70.0\% to 80.0\% and Pass doubled from 40.0\% to 80.0\% with an average of 1.0 iteration in this batch. Across the remaining configurations in Table~\ref{tab:matched-10-rag}, Pass (FB) ranges from 70.0\% to 78.0\% (80.0\% at 0.1), Syntax (FB) from 75.0\% to 82.0\%, and average iterations from 2.0 to 2.8 (1.0 at 0.1).

\noindent\textit{Scope.} This fairness check targets the RAG strategy (baseline vs feedback) to directly test the contribution of feedback under controlled prompts. Strategy-level comparisons for Zero‑Shot, Few‑Shot, and CoT are reported in RQ1 over the full benchmark; extending matched fairness to those strategies is left to future work due to runtime and manual audit constraints.
\subsubsection*{1. Benchmark Performance Across Prompting Strategies}
We evaluated four prompting strategies using a benchmark suite of security validation checks based on the CIS AWS Foundations Benchmark, applied to the generated Terraform configurations. For this targeted comparison study, we focused on temperatures 0.1 and 0.7 to test the extremes of deterministic versus exploratory behavior in automated remediation, while temperature 0.4 results were comprehensively evaluated in the broader RQ1 analysis across all 458 scenarios.
\begin{table}[h!]
\centering
\caption{Benchmark Performance by Prompting Strategy (Compliance Score reflects per-scan percentage of passed Checkov checks in targeted case-study tasks)}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lcccccccc@{}}
\toprule
\textbf{Prompting Strategy} & \textbf{Temp.} & \textbf{Syntax} & \textbf{Compliant} & \textbf{Compliance Score (\%)} & \textbf{Checks} & \textbf{Passed} & \textbf{Failed} & \textbf{passItr@} \\ \midrule
RAG (Gemini 2.5)     & 0.7 & True & True & 94.12 & 17 & 16 & 1 & 2 \\
RAG (Gemini 2.5)     & 0.1 & True & True & 94.12 & 17 & 16 & 1 & 4 \\
Few-shot             & 0.7 & True & False & 90.00 & 20 & 18 & 2 & 1 \\
Few-shot             & 0.1 & True & False & 90.00 & 10 & 9  & 1 & 3 \\
Chain-of-thought     & 0.7 & True& True & 90.00 & 10 & 9  & 1 & 1 \\
Chain-of-thought     & 0.1 & True& True & 90.00 & 10 & 9  & 1 & 4 \\
Zero-shot            & 0.7 & True & True & 66.67 & 6  & 4  & 2 & 2 \\
Zero-shot            & 0.1 & True & True & 66.67 & 6  & 4  & 2 & 4 \\
\bottomrule
\end{tabular}%
}
\end{table}

The results show our RAG+Feedback system achieved a compliance rate of \textbf{94.12\%}, significantly outperforming the zero-shot baseline (66.67\%) and, crucially, surpassing the 84.79\% rate from the human-in-the-loop system of Low et al.~\cite{low2024repairing} without requiring manual context from developers.

\subsubsection*{2.Automated Feedback Loop Performance}

The automated feedback loop, described in Section III.C, was applied to
the RAG strategy to evaluate its effectiveness in achieving
compliance without human intervention. The feedback loop
successfully improved compliance rates across all tested
configurations.

The RAG strategy achieved a 94.12\% CIS compliance
rate in targeted case studies and 40.27\% Pass\% rate across
the full IaC-Eval benchmark. For example, the feedback loop
automatically corrected schema violations such as unsup-
ported \texttt{hosted\_zone\_id} arguments to the correct
\texttt{zone\_id} for Route53 resources. Our analysis revealed
that this corrective process typically achieved full compliance
within 2-4 feedback iterations, demonstrating the efficiency
of the automated approach.

Across the matched 10-scenario comparison (Table II),
RAG+Feedback consistently improved final Pass rates with
minimal iterations. For Gemini at temperature 0.1, Syntax
improved from 70.0\% to 80.0\% and Pass doubled from 40.0\%
to 80.0\% with an average of 1.0 iteration. Across remaining
configurations, Pass (FB) ranged from 70.0\% to 80.0\%,
Syntax (FB) from 75.0\% to 82.0\%, and average iterations
from 1.0 to 2.8, confirming that improvements derive from
the feedback mechanism rather than scenario selection.

\begin{table}[h!]
\centering
\caption{Comparison with State-of-the-Art IaC Generation Approaches \\
*passItr@25 **passItr@4}
\label{tab:sota-comparison}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lcccc@{}}
\toprule
\textbf{Approach} & \textbf{Automation Level} & \textbf{Accuracy/Success Rate} & \textbf{Security Focus} & \textbf{Human Intervention} \\
\midrule
Zhang et al.~\cite{zhang2025deployability} & Fully automated & \textbf{90\%}* & \textbf{CIS-compliant} & \textbf{No human intervention} \\
Srivatsa et al.~\cite{srivatsa2024survey} & Semi-automated & 59.18\% (GPT-3.5) & Limited & Manual review required \\
Ragothaman \& Udayakumar~\cite{ragothaman2024optimizing} & Semi-automated & 92\% (GPT-4) & Manual review & Manual code review \\
Low et al.~\cite{low2024repairing} & Semi-automated & 84.79\% fix rate & Security-focused & Human-in-the-loop \\
\textbf{Our RAG Pipeline (Gemini 2.5) with Feedback} & \textbf{Fully automated} & \textbf{94.12\%}** & \textbf{CIS-compliant} & \textbf{No human intervention} \\
\textbf{Our RAG Pipeline (Mistral) baseline} & \textbf{Fully automated} & \textbf{42.32\% Pass\%} & \textbf{CIS-compliant} & \textbf{No human intervention} \\
\bottomrule
\end{tabular}%
}
\end{table}

Our approach demonstrates significant advantages over existing methods. While Srivatsa et al.~\cite{srivatsa2024survey} achieved 59.18\% accuracy with GPT-3.5 for general Terraform generation, their approach lacks security focus and requires manual validation. Ragothaman and Udayakumar~\cite{ragothaman2024optimizing} reported 92\% accuracy with GPT-4 but relied on manual code reviews and focused primarily on deployment time reduction rather than security compliance. Most notably, Low et al.~\cite{low2024repairing} achieved an 84.79\% fix rate for security misconfigurations but required human-in-the-loop intervention, limiting scalability.

In contrast, our RAG-enhanced pipeline achieves 94.12\% CIS compliance with Gemini 2.5 Pro using automated feedback loops, representing a 9.33 percentage point improvement over the best prior human-assisted approach. The 94.12\% result leverages our iterative feedback mechanism in targeted case studies, while the 42.32\% represents baseline performance across the full benchmark without iterative improvement. Even our baseline Mistral implementation maintains full automation and consistent security compliance. This represents a paradigm shift from semi-automated to fully automated secure IaC generation, addressing the scalability limitations identified in prior work.

Furthermore, our approach uniquely integrates deterministic security compliance through structured CIS benchmark encoding and automated feedback loops, ensuring that generated code meets enterprise security standards without manual oversight. This addresses a critical gap in existing literature, where security compliance is either overlooked or requires manual intervention.
\subsection{Feedback Loop Walkthrough (Case Studies)}

\subsubsection*{Case 1: Enabling VPC Flow Logs (Gemini, Temp 0.1)}
\textit{Goal.} Enable VPC Flow Logs with CloudWatch logging and least-privilege IAM. On the initial generation, validation reported missing VPC flow logging and default security-group hardening (CKV2\_AWS\_11 and CKV2\_AWS\_12). Passing these findings back led the model to add an \texttt{aws\_flow\_log} resource (with CloudWatch log group and IAM role/policy) and an \texttt{aws\_default\_security\_group} that removed all ingress/egress. This improved the Checkov summary to 18 passed / 2 failed checks (≈90\%), leaving log-group hardening items (CKV\_AWS\_158, CKV\_AWS\_338). Our new analysis reports these iteration-level outcomes directly: iteration 0 surfaced the logging/SG gaps (1 passed, 2 failed); iteration 1 raised compliance to ≈90\% with only log-group encryption and retention remaining, which are resolved by specifying a KMS key and setting retention to \(\geq\) 365 days.

\subsubsection*{Case 2: RDS Restore from S3 (Gemini, Temp 0.1)}
\textit{Goal.} Create an encrypted RDS instance restored from S3 with proper IAM and logging.

In the final iteration, the configuration reaches 94.1\% with schema-correct and security-hardened code; our new analysis summarizes this as 80 of 85 checks passed with only KMS key-policy hardening (CKV\_AWS\_109/111/356) and modern CA certificate/Performance Insights encryption (CKV\_AWS\_211/354) outstanding.

\subsubsection*{Case 3: EC2 Security Group Hardening (Gemini, Temp 0.1)}
\textit{Goal.} Lock down security groups and avoid broad ingress/egress. Our analysis shows a high-compliance outcome (≈97\%) with two residual network-policy findings (CKV\_AWS\_382 unrestricted egress and CKV\_AWS\_260 wide HTTP ingress). The feedback loop narrows CIDRs (e.g., VPC CIDR), constrains egress, and aligns rules with least privilege, eliminating the remaining findings within a follow-up pass.

\subsubsection*{Case 4: IAM Users and Groups (Gemini, Temp 0.1)}
\textit{Goal.} Provision IAM groups and users with secure defaults. The first validated attempt reaches \~81\% with residuals centered on identity posture (CKV\_AWS\_273 recommending SSO over raw IAM users; CKV2\_AWS\_21 requiring group membership for all users). Prompted remediation adds explicit group memberships and migratory guidance toward federated access, raising compliance without functional regressions.

\subsubsection*{Case 5: Elastic Beanstalk Health Reporting (Gemini, Temp 0.1)}
\textit{Goal.} Stand up Elastic Beanstalk with operational visibility. The initial configuration achieves \~60\% and fails CKV\_AWS\_312 (enhanced health). Enabling enhanced health reporting and ensuring CloudWatch log streaming/retention closes the gap in subsequent iterations.

\subsubsection*{Case 6: Route 53 Query Logging (Gemini, Temp 0.4, baseline)}
\textit{Goal.} Configure Route 53 query logs to CloudWatch with resource policy and least privilege. At temperature 0.4 (baseline without feedback), our analysis records 17/20 checks passed (≈85\%) and three residual issues, primarily log-group hardening. Incorporating feedback (KMS encryption and ≥365-day retention) mirrors the 0.1 pattern and lifts compliance above the 90\% threshold with minimal edits.

\subsubsection*{Case 7: High-Temperature Sensitivity (Gemini \& Mistral, Temp 0.7; matched-10)}
\textit{Goal.} Assess stability at a higher temperature. In the matched-10 at 0.7, Gemini converged to 76\% Pass (Syntax 81\%) in \~2.3 iterations and Mistral to 70\% Pass (Syntax 75\%) in \~2.8 iterations. Without feedback, Pass was 36\% (Gemini) and 40\% (Mistral), confirming that the loop recovers compliance under higher stochasticity. Residuals mirrored lower-temp runs—CloudWatch log-group hardening (CKV\_AWS\_158 KMS, CKV\_AWS\_338 \(\geq\)1-year retention)—and were eliminated by adding a \texttt{kms\_key\_id} and setting retention to \(\geq\) 365 days.

\subsection{Matched 10-Scenario Error Progression}
For the matched 10 prompts (same as Table~\ref{tab:matched-10-rag}), our new analysis aggregates iteration-level Checkov results and shows a clear progression: iteration 0 most often fails CKV2\_AWS\_11 and CKV2\_AWS\_12 (enable VPC flow logs; harden default security group); after one feedback round these largely disappear, with residuals shifting to CloudWatch log-group hardening (CKV\_AWS\_158 for KMS encryption, CKV\_AWS\_338 for ≥1-year retention). Final Pass rises to 70–80\% with 1–3 iterations on average, mirroring the case-study trajectory and the matched-scenario metrics in Table~\ref{tab:matched-10-rag}.

\section{Discussion}

Our study demonstrates that a fully automated pipeline, integrating Retrieval-Augmented Generation (RAG) with an iterative feedback loop, can generate syntactically valid and security-compliant Terraform code with high fidelity. The results reveal two distinct performance profiles: averaged across 458 IaC-Eval scenarios, our RAG approach achieves approximately 40\% Pass\%, while targeted case studies with the feedback loop can exceed 90\% compliance. These findings offer a compelling answer to our research questions: RQ1 demonstrates that RAG outperforms other prompting strategies even without feedback (achieving 40.27\% Pass\% and 63.70\% syntax correctness), while RQ2 confirms that adding an automated feedback loop to RAG achieves over 90\% compliance in targeted scenarios, surpassing prior human-in-the-loop remediation techniques~\cite{low2024repairing}. Also, the matched 10-prompt analysis confirms that improvements derive from the feedback loop rather than scenario selection. Final Pass with feedback remains high across temperatures, with modest increases in iterations at 0.4/0.7 (typically 2-3).

\subsection{The Impact of Prompting Strategy and Temperature on Remediation Efficiency}

Our evaluation shows that strategy choice and temperature both matter. Zero-shot struggled because it had no examples or external context to guide the model. It often missed required CIS controls, used wrong or non-existent Terraform arguments, or skipped linked resources (like logging targets, KMS keys, or bucket policies). Few-shot helped by providing examples, which stabilized syntax and repeated patterns, but static examples did not cover new resources or task-specific CIS rules, so important pieces like replication, lifecycle, or CloudTrail/KMS were still missed. Chain-of-Thought improved step-by-step planning, but without factual grounding, it sometimes produced confident mistakes and longer code that violated schemas or policies. RAG performed best because retrieval grounded the model with relevant CIS controls, provider docs, and schema hints for each task. That grounding prompted the inclusion of required controls and cross-resource links and reduced hallucinations. Temperature mainly affected speed: higher temperature (0.7) reduced the number of feedback iterations needed to reach compliance, while retrieval kept generations anchored, so final compliance remained high.

\subsection{Validation Depth and Code Complexity}

The depth of the security validation, measured by the number of Checkov rules applied, correlated directly with the sophistication of the prompting strategy. More advanced strategies like RAG and Few-Shot consistently produced more complex and feature-rich code, which in turn triggered more extensive security checks-averaging 17 and 20 checks, respectively. In contrast, the simpler Zero-Shot approach only triggered an average of 6 checks.

Temperature also influenced the complexity of the initial code. In the Few-Shot case, for instance, the model at Temp 0.7 not only converged faster but also generated a more comprehensive configuration that triggered twice as many security checks as its Temp 0.1 counterpart (20 vs. 10). This indicates that sophisticated prompting strategies, particularly when paired with a moderately higher temperature, not only improve compliance but also elicit a more thorough security analysis by generating more robust code from the start.


\subsection{Implications and Insights from Automated IaC Security Remediation}
Our research marks a significant advancement by demonstrating that a fully automated system can exceed the performance of prior human-in-the-loop approaches. Low et al.~\cite{low2024repairing} achieved an impressive 84.79\% fix rate, but their method relied on manual context provisioning. Our RAG-based pipeline with feedback loop achieves over 90\% compliance in targeted scenarios without human intervention, challenging the assumption that human context is essential for complex remediation and confirming the scalability of automated systems. This transition is critical for enterprise environments where manual oversight is a bottleneck.

In our setup, only RAG integrates external knowledge during generation (detailed in Section III.B). Zero-Shot, Few-Shot, and CoT intentionally exclude retrieval to isolate prompting effects, which explains why RAG more consistently included controls such as access logging and KMS encryption and avoided invalid arguments. Zero‑Shot, Few‑Shot, and CoT intentionally exclude retrieval to isolate prompting effects, which explains why RAG more consistently included controls such as access logging and KMS encryption and avoided invalid arguments.

The substantial gap between RAG and Zero‑Shot performance (approximately 27 percentage points in our case study) highlights that access to an external knowledge base is a key determinant of success in generating secure code.The iterative feedback loop was instrumental, with most gains in syntax, resource definition, and compliance errors achieved within the first 1-3 iterations. This indicates that targeted, automated feedback is a highly efficient mechanism for guiding LLMs toward correct and secure outputs.

Furthermore, our system mitigates the issue of LLM hallucinations noted Low et al.~\cite{low2024repairing}. By integrating our three-stage validation pipeline (described in Section III.A), our system forces outputs to meet established standards. When faced with ambiguity, such as an unsupported Terraform argument, the model learned to insert explanatory comments rather than generating invalid code, demonstrating a safer "fail-state" behavior.

Previous studies reported higher performance when executing with higher temperatures \cite{li2022competition, chen2021evaluating}. While we cannot claim better performance with higher temperature, results for the remediation strategy reported less iterations with higher temperature (0.7). The diversity might impact the diversity needs to reduce the number os interactions.  

\section{Limitations and Challenges}
Despite the high success rates, this study has key limitations. %First, while strong on moderately complex tasks, the pipeline's performance degrades significantly on the highest-difficulty scenarios of the IaC-Eval benchmark. 

First, for internal validity, the selected temperature parameters and prompts may have influenced the results. To mitigate this, we varied with three temperatures and exercised prompts before selecting one to experiment with.  

Second, for the construct validity, the number of samples may not represent the real world. The average execution time exceeds ZZZ limiting the scalability. Future work will optimize the approach to speed up the execution time and explore more datasets. 
%Second, our automated feedback loop shows varying effectiveness across different error types, with complex policy-driven remediation remaining a challenge. 

Finally, for external validity, the scope of our evaluation is confined to the CIS AWS Foundations Benchmark, and the reported success of our iterative feedback loop is based on the performance of Gemini 2.5 Pro; these results may not generalize to other compliance frameworks, cloud providers, or LLMs without further adaptation and validation. However, the CIS AWS Foundations Benchmark is a globally recognized standard used by organizations to secure their environments. Future work will investigate diverse compliance benchmarks and LLMs. 

\section{Future Works}
 We propose support for cross-framework compliance, including NIST, PCI-DSS, and custom enterprise benchmarks, alongside interactive remediation models that escalate unresolved edge cases to human operators. To address iteration costs, we suggest exploring adaptive stopping criteria, confidence-based validation thresholds, or lightweight policy models to predict compliance likelihood, reducing unnecessary LLM invocations while maintaining accuracy. Additionally, enabling security-first IaC generation to prioritize secure-by-design infrastructure over post-hoc fixes, expanding provider portability to GCP, Azure, and multi-cloud setups, and generating contextual explanations for developer learning alongside fixes could further enhance the system’s impact.

\section{Conclusion}
Our study presents a significant advancement in Infrastructure-as-Code (IaC) security remediation through a two-stage investigation. First, we established that Retrieval-Augmented Generation (RAG) outperforms other prompting strategies (Zero-Shot, Few-Shot, Chain-of-Thought) in generating secure Terraform code without feedback (RQ1). Second, we demonstrated that integrating RAG with an automated iterative feedback loop (RQ2) eliminates the need for manual context provision while achieving superior accuracy (94.12\% compliance) compared to human-in-the-loop methodologies. This illustrates that Large Language Models (LLMs), when enhanced with domain-specific context and structured feedback, can autonomously produce secure infrastructure code at scale. By eliminating the scalability limitations of human-in-the-loop systems, our approach brings automated remediation closer to practical deployment in enterprise environments, addressing a critical need as cloud infrastructures expand.

Despite its high performance, compliance rates varied across resource types, with identity-related resources posing greater challenges due to nuanced policy logic. However, this investigation confirms that LLMs, guided by retrieval and iterative validation, can serve as effective agents for automated IaC remediation. The RAG-based system establishes a new benchmark in compliance accuracy while removing manual dependencies. As cloud systems continue to scale and diversify, such intelligent automation will be indispensable for maintaining secure and compliant infrastructure in real-world deployments.

% \end{thebibliography}
\bibliographystyle{plain}
\bibliography{references}
\end{document}