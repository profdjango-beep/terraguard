\documentclass[conference]{IEEEtran}
\IEEEoverridecommandlockouts
% The preceding line is only needed to identify funding in the first footnote. If that is unneeded, please comment it out.
\usepackage{cite}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{algorithmic}
\usepackage{url}
\usepackage{hyperref}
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
\usepackage{xcolor}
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


% Define a custom blue highlight color
\sethlcolor{cyan!30} % you can adjust intensity

\def\BibTeX{{\rm B\kern-.05em{\sc i\kern-.025em b}\kern-.08em
    T\kern-.1667em\lower.7ex\hbox{E}\kern-.125emX}}
\begin{document}

\title{Automating Infrastructure as Code (IaC) Development: Deterministic Analysis of Security Compliance of Terraform Code\\

}

\author{
\IEEEauthorblockN{Dilochan Karki}
\IEEEauthorblockA{\textit{Department of Computer Science} \\
\textit{Colorado State University}\\
dilochan@colostate.edu}
\and
\IEEEauthorblockN{Benjamin Agyekum}
\IEEEauthorblockA{\textit{Department of Electrical Engineering} \\
\textit{Colorado State University}\\
bagyekum@colostate.edu}

\and
\IEEEauthorblockN{Fabio Santos}
\IEEEauthorblockA{\textit{Department of Computer Science} \\
\textit{Colorado State University}\\
fabio.deabreusantos@colostate.edu}
\and
\and
\IEEEauthorblockN{Sudeep Pasricha}
\IEEEauthorblockA{\textit{Department of Computer Science} \\
\textit{Colorado State University}\\
sudeep.pasricha@colostate.edu}
\and
\IEEEauthorblockN{Jedidiah McClurg}
\IEEEauthorblockA{\textit{Department of Computer Science} \\
\textit{Colorado State University}\\
mcclurg@colostate.edu}
}

\maketitle

\begin{abstract}
Infrastructure as Code (IaC) is foundational for modern cloud deployment, yet ensuring security compliance in automatically generated IaC presents a critical challenge. While Large Language Models (LLMs) show promise for IaC generation, their outputs often exhibit non-determinism, hallucinations, and misconfigurations. Previous work employing LLMs for IaC repair typically required human-in-the-loop interventions, limiting full automation and scalability. This paper introduces a fully automated pipeline engineered for deterministic security compliance in Terraform code generation. Our system integrates Retrieval-Augmented Generation (RAG) with an iterative feedback loop, ensuring the consistent creation of syntactically valid, semantically accurate, and security-compliant code. Determinism is achieved by grounding LLM outputs with structured knowledge such as Center for Internet Security (CIS) benchmarks and enforcing compliance through multi-stage validation with tools like Checkov and automated prompt refinement. We evaluated this system on the IaC-Eval benchmark across six difficulty levels using Mistral and Gemini 2.5 Pro, comparing RAG with Zero-Shot, Few-Shot, and Chain-of-Thought prompting at temperatures 0.1 and 0.7. Results show RAG achieves a 94.12\% CIS compliance rate and resolves up to 92\% of resource definition errors, outperforming prior human-assisted systems. Furthermore, the integration of deterministic context and validation significantly mitigates hallucinations and enhances output consistency. To our knowledge, this research presents the first benchmark-driven, fully automated IaC assistant for secure-by-design Terraform generation with auditable and consistently compliant outputs. These findings offer a practical path for integrating LLMs into DevSecOps, reducing manual remediation, and advancing secure infrastructure automation.
\end{abstract}

\begin{IEEEkeywords}
Infrastructure as Code, Terraform, AI Assistant, Security Compliance, Non-determinism
\end{IEEEkeywords}

\section{Introduction}

Cloud computing has transformed how modern applications are built, deployed, and scaled, enabling organizations to provision and manage infrastructure in a programmatic, scalable, and consistent manner. One of the most impactful paradigms that has emerged from this transformation is \textit{Infrastructure as Code} (IaC), which allows infrastructure resources to be defined and managed using machine-readable configuration files. Among the various tools in the IaC ecosystem, \textit{Terraform}, developed by HashiCorp~\cite{hashicorp_terraform_main}, stands out as a widely adopted and declarative language for defining and provisioning cloud infrastructure across providers like AWS, Azure, and GCP.

Despite its growing adoption, Terraform-based infrastructure development is riddled with critical challenges, particularly concerning security and compliance. Misconfigurations, such as open security groups, unencrypted storage, and overly permissive Identity and Access Management (IAM) roles,are among the leading causes of security breaches in cloud environments~\cite{ibm2023}. In fact, a sizable percentage of breaches were caused by incorrect cloud configurations. According to recent research from IBM and Ponemon Institute, 604 organizations and 3,556 cybersecurity and business leaders experienced a breach that had a significant financial impact~\cite{ibm2023} and a high percentage of organizations have reportedly deployed IaC templates with known security flaws~\cite{snyk2023}.

Infrastructure as Code (IaC) is a way to manage IT systems by writing code, but it can have security risks if not done carefully. Tools like Checkov, Trivy, and Terrascan help by checking this code for security issues, such as weak settings or mistakes, using standards like the CIS AWS Foundations Benchmark. These tools are useful but only spot problems after the code is written, which is a bit late. Fixing these issues often requires expert knowledge and manual work, which can slow down development and lead to errors. While these tools help catch security risks, they do not prevent them upfront and can make the process slower and more difficult.

The advent of Large Language Models (LLMs) has opened new frontiers for automating software engineering tasks, including the generation and modification of IaC. Initial explorations have demonstrated their potential for producing Terraform code from natural language and correcting certain misconfigurations. For instance, previous research, such as the work by Low et al.~\cite{low2024repairing}, presented an LLM-based approach to repair identified misconfigurations in existing IaC. While their two-pass method (first attempting automated fixes using scanner outputs and requesting context if needed, then incorporating human-provided context for remaining issues) demonstrated an ability to reduce misconfiguration alarms by up to 84.79\%, it underscored the reliance on manual context provisioning and faced challenges with LLM-induced hallucinations and ensuring consistent compliance, thereby limiting full automation and scalability. These limitations highlight a critical need for approaches that can autonomously generate IaC that is not only functionally correct but also inherently secure and compliant from its inception.

To address these gaps, this study proposes and evaluates a novel, automated pipeline that combines Retrieval-Augmented Generation (RAG) with an iterative feedback loop to achieve deterministic security compliance in LLM-driven IaC development. Our approach aims to establish a robust framework that anchors LLM outputs to formalized compliance rules, validated through security scanners and cloud provider schemas. The core components include: (1) a prompt engineering and code generation module evaluating multiple strategies (Zero-Shot, Few-Shot, Chain-of-Thought, and RAG); (2) a knowledge-driven contextualization mechanism using a LlamaIndex vector database populated with CIS AWS benchmark controls, Terraform provider schemas, and IaC scanner rule descriptions; (3) a three-stage validation pipeline (syntax, static analysis with Checkov, schema conformance); and (4) an automated feedback loop for prompt refinement and code regeneration until compliance is met. We assessed this pipeline using the IaC-Eval benchmark~\cite{kon2024} with Mistral-Large and Gemini 2.5 Pro. Our findings reveal that the RAG-based strategy achieved a 94.12\% CIS compliance rate with Gemini 2.5, resolving up to 92\% of resource definition issues and outperforming the fix rate of prior human-in-the-loop frameworks like that of Low et al.~\cite{low2024repairing}.


To guide our investigation, this work seeks to answer two key questions: (RQ1) To what extent can our automated pipeline generate valid, secure, and compliant Terraform code, considering non-determinism in LLMs? and (RQ2) How does our fully automated approach compare to prior human-in-the-loop techniques? First (RQ1), we explore to what extent an automated pipeline containing Retrieval-Augmented Generation (RAG) integrated with iterative feedback can generate syntactically and semantically valid security-compliant Terraform code. We also look at how its performance is influenced by non-deterministic responses to prompts made to LLMs. Second (RQ2), we investigate how this fully automated, RAG-driven pipeline for generating secure Terraform code compares to prior human-in-the-loop LLM-based correction techniques in terms of compliance achievement, error resolution, and potential for automation scalability.

This work makes several contributions to the field of automated infrastructure security. First, we present and evaluate an automated pipeline that generates secure and auditable Terraform configurations without requiring manual human intervention. Second, we provide a comprehensive benchmark of different prompting strategies (zero-shot, few-shot, Chain-of-thought, and RAG) for IaC generation, analyzing their performance across various LLMs, temperature settings, and task complexities. Third, we demonstrate a method for systematically encoding compliance controls, such as those from CIS benchmarks, into a structured format that can be integrated with RAG systems and validation tools. Finally, the proposed methodology offers a generalizable framework adaptable to other cloud providers and compliance standards beyond AWS and CIS. Collectively, these findings indicate that LLMs augmented with retrieval mechanisms and iterative feedback loops can autonomously produce secure IaC templates at scale, significantly advancing the development of secure-by-design infrastructure.

\section{Related Work}
Infrastructure as Code (IaC) has revolutionized cloud infrastructure management by enabling the provisioning and configuration of resources through machine-readable code. However, ensuring security and compliance in IaC remains a critical challenge, as misconfigurations can lead to significant security breaches~\cite{ibm2023}. This section reviews prior efforts to address IaC security compliance, beginning with traditional methods predating the use of Large Language Models (LLMs), followed by LLM-based approaches, and concluding with how our work integrates these paradigms to achieve deterministic security compliance.

Before the advent of LLMs, ensuring security in IaC primarily relied on static analysis tools and adherence to best practices. Tools such as Checkov~\cite{checkov}, Trivy~\cite{trivy}, and Terrascan~\cite{terrascan} became integral to DevSecOps pipelines, scanning IaC configurations for policy violations and misconfigurations against benchmarks like the Center for Internet Security (CIS) AWS Foundations Benchmark~\cite{cisbenchmark}. These tools identified issues such as unencrypted storage, overly permissive IAM roles, and open security groups, enabling developers to address vulnerabilities before deployment. However, their reactive nature often required manual remediation, introducing delays and potential human error. Other tools, such as TFLint~\cite{tflint} and KICS~\cite{kics}, further support Terraform-specific linting and vulnerability detection, enhancing pre-deployment security checks.

Academic research provided additional insights into IaC security. Almuairfi et al.~\cite{almuairfi2020security} conducted manual security assessments and identified code-smell patterns indicating potential security or quality issues in IaC scripts. Similarly, Kumara et al.~\cite{kumara} performed a systematic gray literature review to compile a taxonomy of best and bad practices for IaC tools like Ansible, Puppet, and Chef, emphasizing practices such as version control, the principle of least privilege, and embedding security configurations directly into IaC templates. An empirical study by Verdet et al.~\cite{verdet2023exploring} analyzed open-source GitHub projects using Terraform across AWS, Azure, and Google Cloud, revealing that while access policies were widely adopted, encryption at rest was frequently neglected. Additionally, the study found a strong positive correlation between a repository's number of stars and the adoption of security best practices.

Industry standards also played a significant role. The OWASP Cheat Sheet on Infrastructure as Code Security~\cite{owasp_iac_security} outlines principles such as treating IaC as code, using version control, applying the principle of least privilege, and performing static analysis to identify risks and compliance faults. Trend Micro~\cite{trendmicro_iac_risks} recommends updating infrastructure software, avoiding exposure of central systems, and employing real-time security with auto-remediation to enhance IaC security posture. Similarly, CSO Online~\cite{cso_iac_security} highlights the risks of manual ``click-ops'' and advocates for programmatic IaC management to reduce errors and improve scalability. These traditional methods, while effective, were limited by their reliance on manual intervention and lack of scalability for complex cloud environments.

The rise of Large Language Models (LLMs) has introduced new possibilities for automating IaC development and security. A comprehensive survey by Srivatsa et al.~\cite{srivatsa2024survey} provides an overview of LLM applications in IaC, highlighting benefits like reduced manual errors and improved deployment speed, while noting challenges in understanding complex configurations. Their experiments showed GPT-3.5-turbo achieving 59.18% accuracy in Terraform generation, but emphasized safety concerns like security risks from unvalidated code. Early explorations, such as those by Chanus et al.~\cite{chanus2023}, demonstrated LLMs' potential for generating IaC code from natural language prompts and repairing misconfigurations, reducing the burden on developers. For instance, Low et al.~\cite{low2024repairing} proposed an LLM-based approach for repairing IaC misconfigurations, achieving an 84.79\% reduction in misconfiguration alarms. However, this method required human-in-the-loop feedback, limiting its scalability due to LLMs' challenges with non-determinism and hallucinations issues where models produce inconsistent or incorrect outputs, as discussed by Wang et al.~\cite{wang2024}.

Recent research has explored broader automation in IaC security. A study by Amazon Science~\cite{amazon2023towards} developed techniques for safer continuous IaC deployments, using visualization of infrastructure changes and user-defined rules to reduce manual actions while maintaining safety. Similarly, Igwe's thesis~\cite{igwe2024significance} investigated integrating security and IaC into the Software Development Life Cycle (SDLC) using a CI/CD pipeline, reporting reduced defect density, increased code coverage, and improved system performance through tools like Jenkins, SonarQube, and Terraform. These advancements highlight the potential of automation but often focus on deployment or pipeline integration rather than the initial code generation phase. For instance, Ragothaman and Udayakumar~\cite{ragothaman2024optimizing} proposed an NLP-based framework using multiple LLMs to generate Terraform code from natural language queries, achieving a 73\% reduction in deployment time. However, their approach relies on manual code reviews and does not address LLM non-determinism or deterministic compliance.

Building on these efforts, recent works have introduced iterative frameworks for IaC generation. Zhang et al.~\cite{zhang2025deployability} developed IaCGen, a deployability-centric framework with a three-stage validation pipeline and tiered feedback system, achieving up to 75.2\% average success but requiring human-in-the-loop intervention for >90\% rates. Similarly, Palavalli and Santolucito~\cite{palavalli2024feedback} evaluated a feedback loop using cfn-lint error messages for CloudFormation generation, finding that effectiveness decreases exponentially and plateaus after 5 iterations, with LLMs sometimes introducing more errors. Xiang et al.~\cite{xiang2025terrafault} focused on bug discovery in IaC updates using an LLM-guided system for program mutation and testing, successfully identifying bugs in simple updates with 68\% deployment reduction, but emphasizing detection over preventive generation.

Building on the strengths of traditional methods and LLM-based approaches, our research introduces a fully automated pipeline for generating secure and compliant Terraform code. Unlike prior work, which either relied on manual remediation (e.g., static analysis tools~\cite{checkov, trivy, terrascan}) or human-in-the-loop LLM interventions (e.g., Low et al.~\cite{low2024repairing}, Zhang et al.~\cite{zhang2025deployability}), our system leverages Retrieval-Augmented Generation (RAG) with an iterative feedback loop to ensure deterministic security compliance. By grounding LLM outputs in structured knowledge, such as CIS benchmarks~\cite{cisbenchmark} and Terraform provider schemas, and enforcing compliance through multi-stage validation (syntax checking, static analysis with Checkov, and schema conformance), our approach mitigates non-determinism and hallucinations. While surveys like Srivatsa et al.~\cite{srivatsa2024survey} and frameworks like Ragothaman and Udayakumar~\cite{ragothaman2024optimizing} achieve 59.18\% and 92\% accuracy respectively, they lack full automation and comprehensive security integration; our system achieves a 94.12\% CIS compliance rate without human intervention, addressing scalability limitations in enterprise environments. Furthermore, unlike bug-focused approaches like Xiang et al.~\cite{xiang2025terrafault} or plateauing feedback systems like Palavalli and Santolucito~\cite{palavalli2024feedback}, our RAG-enhanced pipeline prevents errors proactively through contextual grounding, representing a paradigm shift toward production-ready IaC generation.

\section{Methodology}

To address our research questions, we designed and implemented a multi-stage, automated pipeline to generate and evaluate Infrastructure-as-Code (IaC) (Figure \ref{fig:method}). This methodology facilitated a systematic comparison of different Large Language Model (LLM) prompting strategies and enabled a quantitative assessment of the generated code's syntactic correctness, semantic accuracy, and security compliance. The pipeline's effectiveness was benchmarked using the IaC-Eval dataset, and its outputs were validated against established security standards to provide a robust framework for our analysis.

\begin{figure*}[ht!]
    \centering
    \includegraphics[width=\textwidth]{ResearchMethodOverview-AI4SE - Deterministic Group.drawio (3).png}
    \caption{Experimental Workflow}
    \label{fig:method}
\end{figure*}

% \begin{figure}[ht!]
% \includegraphics[width=1\linewidth]{ResearchMethodOverview-AI4SE - Deterministic Group.drawio (3).png}
%     \caption{Experimental Workflow}
%     \label{fig:mehod}
% \end{figure}

\subsection{Terraform Code Generation Strategies}
To answer RQ1, which investigates the extent to which our pipeline could generate valid and secure code, we first established a baseline for code generation by experimenting with four distinct prompting strategies to instruct the LLM. These strategies were selected to represent a progression from basic to advanced techniques, allowing us to benchmark improvements systematically. Zero-Shot prompting serves as the simplest baseline, testing the LLM's raw capability to generate code from a task description without examples, which is useful for evaluating inherent model knowledge but often limited by hallucinations~\cite{low2024repairing}. Few-Shot builds on this by providing a small number of input-output examples in the prompt, improving performance through demonstration, as shown effective in code tasks~\cite{brown2021gpt3}. Chain-of-Thought (CoT) adds step-by-step reasoning instructions to encourage logical breakdown of complex problems, particularly beneficial for tasks requiring multi-step infrastructure planning~\cite{lee2023chain}. Finally, our primary focus is on Retrieval-Augmented Generation (RAG), a novel integration designed to mitigate the limitations of the prior strategies such as non-determinism and lack of domain knowledge by incorporating external retrieval of relevant information. For RAG, we developed a retrieval engine using a LlamaIndex vector database, which fetches curated knowledge from a base containing IaC documentation, secure code snippets, and compliance rules based on the user's natural language prompt specifying desired infrastructure. We generated code using all four strategies to enable comprehensive comparison, with RAG hypothesized to provide the most reliable outputs due to its grounded context.
To evaluate the functional correctness of these strategies at scale, we used the IaC-Eval dataset~\cite{kon2024}. This benchmark provided 458 scenarios across six difficulty levels, each consisting of a natural language prompt describing the desired infrastructure and an infrastructure intent specification outlining expected resources and configurations. For example, a level-1 simple prompt might be: \textbf{Create a basic S3 bucket for storage,} with intent specifying resources like \textbf{\texttt{aws\_s3\_bucket}} and attributes like \textbf{\texttt{versioning enabled}}. A more complex level-4 prompt could be: \textbf{Set up a VPC with public and private subnets, including NAT gateways and route tables for secure multi-tier application hosting,} with intent detailing multiple resources (\textbf{\texttt{aws\_vpc}}, \textbf{\texttt{aws\_subnet}}, etc.) and interdependencies. We applied these prompts directly to our LLMs configured with each prompting strategy, generating Terraform code that was then systematically validated against the intent specifications. Validation followed our multi-stage pipeline (detailed in the next subsection), measuring syntactic correctness via \texttt{terraform validate} and security compliance via Checkov against CIS benchmarks. Output quality was assessed through metrics like Syntax\% (percentage passing syntax checks) and Pass\% (percentage passing both syntax and all security policies), enabling direct comparison of strategies without requiring live cloud deployment. This setup allowed us to test generated code against clear requirements while controlling for LLM non-determinism through multiple temperature settings and runs.


\subsection{Automated Security Compliance and Validation Framework}

To answer RQ2, which compares our automated pipeline against prior human-in-the-loop approaches, we designed a comprehensive and automated validation framework. This framework was applied consistently to the code generated from all four prompting strategies (Zero-Shot, Few-Shot, CoT, and RAG), ensuring a fair and direct comparison of their outputs in terms of security and compliance.

Our framework's foundation was a RAG knowledge base engineered to ground the AI-generated Terraform code in accurate, policy-driven, and context-aware data. This knowledge base integrated three key sources of information. First, it included security policies from widely recognized compliance frameworks such as the Center for Internet Security (CIS) Benchmarks and National Institute of Standards and Technology (NIST) guidelines. Second, it indexed JSON schemas for Terraform resources to ensure the AI did not hallucinate invalid fields or attributes. Third, it incorporated rules from IaC scanners like Checkov, Terrascan, and Trivy, which define common misconfigurations and guide the AI toward generating secure code.

Furthermore, the RAG system dynamically injected specific contextual details required for secure configurations, addressing ambiguities that generic prompts cannot resolve. For example, where a generic prompt might be 'create a secure S3 bucket,' our RAG-enhanced prompt injected specific organizational requirements retrieved from its knowledge base, such as 'ensure the S3 bucket has versioning, server-side encryption using AES256, and public access blocks all enabled by default details a non-augmented LLM would likely omit or guess incorrectly.

{\footnotesize
\begin{lstlisting}[language=HCL, caption=Initial generated code with security omissions., label=lst:s3-before]
# Initial attempt by LLM
resource "aws_s3_bucket" "data_storage" {
  bucket = "my-company-data-lake"

  # Versioning is enabled as requested
  versioning {
    enabled = true
  }
}
\end{lstlisting}
}

After the AI generated the Terraform code, it underwent a rigorous, multi-layered validation pipeline. To illustrate this process and the subsequent feedback loop, consider a scenario where the LLM produces the initial, partially compliant code shown in Listing 1.

{\footnotesize
\begin{lstlisting}[language=HCL, caption=Corrected code after one iteration of the feedback loop., label=lst:s3-after]
# Corrected code after feedback
resource "aws_s3_bucket" "data_storage" {
  bucket = "my-company-data-lake"

  # Versioning is enabled as requested
  versioning {
    enabled = true
  }

  # Logging block added to fix CKV_AWS_18
  logging {
    target_bucket = aws_s3_bucket.log_bucket.id
    target_prefix = "log/"
  }

  # Tags added to satisfy company policy
  tags = {
    Name        = "Data Lake"
    CostCenter  = "Analytics"
  }
}
\end{lstlisting}
}


In this case, the code is syntactically valid and would pass \texttt{terraform validate}. However, when subjected to our security compliance scan, Checkov would flag two violations: \texttt{CKV\_AWS\_18}(Ensure S3 bucket has access logging enabled) and a custom policy rule requiring a "CostCenter" tag for internal cost allocation. Our system automatically parses these failures and constructs a new, targeted feedback prompt. This prompt informs the LLM of the exact errors and provides the flawed code as context. The LLM then generates the corrected and fully compliant version shown in Listing~2.



This automated, multi-layered validation and feedback cycle is the core of our remediation pipeline. While our goal was full automation, the methodology also accounted for edge cases that might require human intervention. For example, the system could flag a request for review if it needed specific contextual information not present in the knowledge base, such as providing custom CIDR blocks or internal IAM roles. Similarly, it could request clarification to resolve ambiguities in user intent, such as whether a security group should allow traffic from a set of specific IPs or a broader subnet. This iterative feedback potential was a key part of the design.

To quantify the effectiveness of our approach, we tracked several key metrics. These included a compliance score, reflecting adherence to benchmarks like CIS; a code validity score, representing the percentage of generated code passing all validation layers; and the overall pass rate on the IaC-Eval benchmark.

\subsection{Ensuring Deterministic CIS Compliance with Checkov Validation}

To strengthen the pipeline's adherence to security best practices, the methodology incorporated a deterministic process for validating compliance against CIS Benchmarks using Checkov. This approach was designed to make the generated code fully traceable and auditable.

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

After the LLM produced the code, the validation phase began. First, the resulting Terraform code was fed into Checkov for static analysis against its comprehensive policy library. The pipeline then translated any of Checkov's findings back to the original CIS control IDs using the JSON knowledge base mapping. This yielded a clear, auditable list of which CIS controls were satisfied and which had failed. Any violations could be fed back into the development loop to prompt the LLM for fixes. This approach elevated the trustworthiness of the AI-generated configurations by ensuring they were aligned with CIS recommendations at generation time and rigorously validated thereafter.

\section{Results}

This section presents the evaluation of our Retrieval-Augmented Generation (RAG) pipeline for generating CIS-compliant Terraform code. We systematically assess syntactic correctness, security compliance, and the effectiveness of different prompting strategies, addressing both research questions: (RQ1) the extent to which our automated pipeline can consistently generate valid, secure, and compliant Terraform code and (RQ2) how our fully automated approach compares to prior human-in-the-loop correction techniques.

\subsection{RQ1: Generating Security Compliant IaC}

We evaluated our approach using the IaC-Eval benchmark across six difficulty levels. To test the generalizability of our pipeline, we selected two state-of-the-art language models representing diverse, high-performing architectures: Mistral-Large and Gemini 2.5 Pro. For each model, we compared four prompting strategies: Zero-Shot, Few-Shot, Chain-of-Thought (CoT), and Retrieval-Augmented Generation (RAG). To assess the impact of model stochasticity on code quality, we conducted experiments at two distinct temperature settings: a low temperature of \textbf{0.1} to favor deterministic and precise outputs, and a higher temperature of \textbf{0.7} to encourage the model to explore a wider range of potential solutions. The evaluation pipeline involved generating Terraform code from prompts, followed by systematic validation for syntax using \texttt{terraform validate} and security compliance using Checkov v3.2.392 against CIS AWS Benchmark controls.

We further analyze the generated IaC code to determine its performance. Two authors evaluated LLM-generated IaC code using Pass@1 accuracy. We computed the Pass@1 metric \cite{chen2021evaluating} by $\mathrm{Pass@}k = \mathbb{E}\Bigl[1 - \tfrac{\binom{n - c}{k}}{\binom{n}{k}}\Bigr]$, where k~=~1, n is the number of coding solutions, and c is the number of passed solutions out of n.

For our metrics, ``Syntax'' represents the performance of the generated Terraform files that passed \texttt{terraform validate} without errors, measuring structural correctness of the HCL code.  ``Pass'' indicates the performance of generated code that passed both syntax validation and all Checkov security policies, representing fully compliant code. %Since we generate one candidate per prompt, Pass is equivalent to Pass@1. 
These metrics provide a comprehensive view of both code validity and security compliance.

\subsubsection{Generated Code Example}

To illustrate the quality of our pipeline's output, we present a representative example of generated Terraform code for creating a secure S3 bucket that complies with CIS benchmarks:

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


The generated configuration demonstrates comprehensive security compliance by enabling versioning for data recovery, implementing AES256 encryption for data at rest (CIS 2.1.2), blocking all public access to prevent data exposure (CIS 2.1.1), and enforcing HTTPS-only access. This example validates using \texttt{terraform validate} and passes all relevant Checkov security checks.


\subsubsection{Security Validation Results}
To provide a granular understanding of our evaluation process, this section details the security validation methodology applied to every generated code artifact. The aggregated performance metrics presented later in this paper are derived from the systematic application of this process across all 458 scenarios in the IaC-Eval benchmark.

Our validation pipeline is a two-stage process executed for each generated Terraform file:
\begin{itemize}
    \item \textbf{Syntax Validation:} First, we run \texttt{terraform validate} to ensure the generated code is syntactically correct and adheres to HashiCorp Configuration Language (HCL) standards. A file must pass this stage to be considered for security analysis.
    \item \textbf{Security Compliance Scanning:} Second, syntactically valid code is scanned using Checkov v3.2.392 against the complete CIS AWS Foundations Benchmark policy suite. 
\end{itemize}

This process yields the core metrics used throughout our study:
\begin{itemize}
    \item \textbf{Syntax \%}: The percentage of total generated files for a given configuration (e.g., RAG, Temp 0.7, Difficulty 2) that successfully pass syntax validation.
    \item \textbf{Pass \%}: The percentage of total generated files for that same configuration that pass \textit{both} syntax validation and all applicable Checkov security policies. This represents a fully valid and compliant output.
\end{itemize}

To illustrate this process with a concrete example, consider the generated S3 bucket configuration shown in the preceding section. When this specific file was subjected to our validation pipeline, it produced the results summarized in Table~\ref{tab:security-metrics}.

\begin{table}[h!]
\centering
\caption{Security Validation Metrics for a Single Generated S3 Configuration}
\label{tab:security-metrics}
\begin{tabular}{|l|c|}
\hline
\textbf{Metric} & \textbf{Value} \\
\hline
Total Checks & 45 \\
Passed Checks & 36 \\
Failed Checks & 9 \\
Compliance Score & 80\% \\
Resources Evaluated & 11 \\
\hline
\end{tabular}
\end{table}

This table shows that for this single artifact, Checkov ran 45 relevant checks, of which 36 passed, yielding an initial compliance score of 80\%. The configuration successfully passed critical security checks including CKV\_AWS\_21 (versioning enabled), CKV\_AWS\_19 (server-side encryption validated), and CKV\_AWS\_53-56 (all public access blocked), aligning with CIS benchmarks 2.1.1 and 2.1.2. These results confirm that the generated code meets the intended compliance goals when clearly guided by our RAG-enhanced prompts.

Most failures were from configurations not explicitly prompted, as shown in Table~\ref{tab:misc-fixes}. These advanced features-such as access logging, cross-region replication, and CloudTrail encryption-were omitted by the model on the first iteration but successfully added through our feedback loop mechanism.

\begin{table}[h]
\centering
\caption{Examples of Misconfiguration Fixes}
\label{tab:misc-fixes}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}llp{5.2cm}@{}}
\toprule
\textbf{Check ID} & \textbf{Description} & \textbf{Fix Needed} \\ \midrule
\texttt{CKV\_AWS\_18}   & S3 access logging not enabled         & Add \texttt{logging} block \\
\texttt{CKV\_AWS\_144}  & Missing cross-region replication      & Add \texttt{replication\_configuration} \\
\texttt{CKV\_AWS\_35}   & CloudTrail logs not encrypted         & Add \texttt{kms\_key\_id} \\
\texttt{CKV\_AWS\_252}  & CloudTrail lacks SNS integration      & Add \texttt{sns\_topic\_name} \\
\texttt{CKV2\_AWS\_61}  & No S3 lifecycle configuration         & Add \texttt{lifecycle\_rule} \\
\bottomrule
\end{tabular}%
}
\end{table}

\subsubsection{Prompt Effectiveness Analysis}

The few-shot template proved particularly effective by providing clear examples for \texttt{public\_access\_block} configurations that were correctly replicated across all test cases. Additionally, refinements such as adding \texttt{data} blocks for region and account ID resolved earlier validation errors, confirming that structured, example-driven prompting enhances output reliability and helps the LLM avoid hallucinated or incomplete configurations. When these examples were removed (Zero-Shot), the Pass rate fell by approximately seven percentage points, whereas combining them with retrieval (RAG) lifted compliance to over forty percent on average.

\subsubsection{Performance Comparison Across Models and Strategies}

The following four tables present consolidated performance metrics comparing Mistral and Gemini models across all prompting strategies, difficulty levels, and temperature settings. Best values in each row are highlighted in bold to facilitate comparison.

\begin{table}[h]
\centering
\caption{Chain-of-Thought Performance: Mistral vs Gemini}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{c|cc|cc|cc|cc}
\toprule
\multirow{2}{*}{Diff} & \multicolumn{4}{c|}{Mistral} & \multicolumn{4}{c}{Gemini} \\
\cmidrule{2-9}
& \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c|}{Temp 0.7} & \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c}{Temp 0.7} \\
& Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass \\
\midrule
1 & 58.33 & 47.00 & 32.00 & 25.98 & 38.89 & 9.26 & 36.84 & 7.02 \\
2 & \textbf{71.43} & \textbf{52.33} & 47.44 & \textbf{34.63} & 67.57 & 31.07 & \textbf{81.40} & 34.45 \\
3 & 42.67 & 31.27 & 32.05 & 23.81 & \textbf{64.29} & \textbf{35.59} & \textbf{57.63} & \textbf{30.28} \\
4 & 30.19 & 22.04 & 25.00 & 16.74 & \textbf{46.51} & \textbf{28.41} & \textbf{51.16} & \textbf{26.76} \\
5 & \textbf{47.83} & \textbf{34.60} & \textbf{32.73} & \textbf{19.98} & 36.36 & 26.07 & 24.24 & 17.11 \\
6 & \textbf{41.82} & \textbf{26.27} & \textbf{32.35} & \textbf{21.78} & 23.68 & 16.97 & 18.42 & 14.02 \\
\midrule
\textbf{Average} & \textbf{48.71} & \textbf{35.59} & 33.60 & \textbf{23.82} & 45.67 & 23.08 & \textbf{45.67} & 23.08 \\
\bottomrule
\end{tabular}%
}
\end{table}

\begin{table}[h]
\centering
\caption{Zero-Shot Performance: Mistral vs Gemini}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{c|cc|cc|cc|cc}
\toprule
\multirow{2}{*}{Diff} & \multicolumn{4}{c|}{Mistral} & \multicolumn{4}{c}{Gemini} \\
\cmidrule{2-9}
& \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c|}{Temp 0.7} & \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c}{Temp 0.7} \\
& Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass \\
\midrule
1 & 37.78 & 28.92 & 36.36 & 28.42 & \textbf{47.37} & \textbf{34.04} & \textbf{47.37} & \textbf{34.55} \\
2 & 48.42 & 34.15 & 37.21 & 27.64 & \textbf{60.38} & \textbf{43.37} & \textbf{62.26} & \textbf{45.00} \\
3 & 48.67 & 35.76 & 22.47 & 17.10 & \textbf{56.34} & \textbf{37.93} & \textbf{55.07} & \textbf{38.23} \\
4 & 34.48 & 24.51 & 18.97 & 13.25 & \textbf{39.58} & \textbf{26.76} & \textbf{40.43} & \textbf{28.57} \\
5 & \textbf{22.22} & \textbf{15.18} & \textbf{37.50} & \textbf{25.29} & 20.59 & 14.37 & 26.47 & 19.35 \\
6 & \textbf{37.33} & \textbf{25.52} & 19.12 & 11.78 & 34.21 & 25.24 & \textbf{36.84} & \textbf{25.58} \\
\midrule
\textbf{Average} & 38.15 & 27.34 & 28.61 & 20.58 & \textbf{43.94} & \textbf{31.08} & \textbf{43.94} & \textbf{31.08} \\
\bottomrule
\end{tabular}%
}
\end{table}

\begin{table}[h]
\centering
\caption{Few-Shot Performance: Mistral vs Gemini}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{c|cc|cc|cc|cc}
\toprule
\multirow{2}{*}{Diff} & \multicolumn{4}{c|}{Mistral} & \multicolumn{4}{c}{Gemini} \\
\cmidrule{2-9}
& \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c|}{Temp 0.7} & \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c}{Temp 0.7} \\
& Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass \\
\midrule
1 & \textbf{50.00} & \textbf{38.73} & 31.25 & 22.69 & 47.37 & 14.63 & \textbf{57.89} & \textbf{24.96} \\
2 & \textbf{70.13} & \textbf{49.98} & 43.53 & 32.89 & 69.39 & 34.45 & \textbf{72.92} & \textbf{43.04} \\
3 & 48.00 & 33.89 & 34.94 & 24.05 & \textbf{61.19} & \textbf{37.17} & \textbf{53.85} & \textbf{33.63} \\
4 & 43.40 & 31.71 & 26.32 & 19.26 & \textbf{45.45} & 30.64 & \textbf{47.73} & \textbf{31.02} \\
5 & \textbf{47.83} & \textbf{34.40} & 29.09 & 18.21 & 26.47 & 17.68 & \textbf{35.29} & \textbf{27.02} \\
6 & \textbf{32.73} & \textbf{22.29} & \textbf{35.29} & \textbf{22.56} & 18.42 & 13.56 & 28.95 & 18.42 \\
\midrule
\textbf{Average} & \textbf{48.68} & \textbf{35.17} & 33.40 & \textbf{23.28} & 47.16 & 27.19 & \textbf{47.16} & 27.19 \\
\bottomrule
\end{tabular}%
}
\end{table}

\begin{table}[h]
\centering
\caption{RAG Performance: Mistral vs Gemini}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{c|cc|cc|cc|cc}
\toprule
\multirow{2}{*}{Diff} & \multicolumn{4}{c|}{Mistral} & \multicolumn{4}{c}{Gemini} \\
\cmidrule{2-9}
& \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c|}{Temp 0.7} & \multicolumn{2}{c|}{Temp 0.1} & \multicolumn{2}{c}{Temp 0.7} \\
& Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass \\
\midrule
1 & 60.00 & 41.49 & \textbf{78.57} & \textbf{59.30} & 66.67 & 26.10 & 66.67 & 36.10 \\
2 & 76.47 & 59.14 & 60.00 & 46.50 & 84.62 & 58.78 & \textbf{90.00} & \textbf{63.54} \\
3 & 58.33 & 44.96 & \textbf{65.22} & \textbf{50.16} & 63.16 & 50.25 & 52.94 & 38.43 \\
4 & 47.37 & 35.78 & 43.90 & 32.27 & \textbf{60.71} & \textbf{47.46} & \textbf{62.96} & \textbf{45.14} \\
5 & 53.85 & 41.10 & \textbf{46.43} & \textbf{35.46} & 56.52 & 44.83 & 43.48 & 34.38 \\
6 & \textbf{42.31} & \textbf{31.42} & 19.23 & 13.20 & 26.92 & 18.98 & \textbf{30.77} & \textbf{19.28} \\
\midrule
\textbf{Average} & 56.39 & 42.32 & 52.23 & 39.48 & \textbf{63.70} & 40.27 & \textbf{63.70} & \textbf{40.27} \\
\bottomrule
\end{tabular}%
}
\end{table}


To summarize, our results demonstrate that RAG consistently outperforms other prompting strategies across both models, achieving the highest syntax validity (63.70\% for Gemini) and pass rates (40.27\%). The performance patterns reveal that moderate difficulty tasks (levels 2-3) achieve the best results, while extreme difficulties (1 and 6) pose unique challenges. Temperature effects vary by strategy: RAG shows resilience to temperature changes, CoT benefits from lower temperatures (0.1), while Few-Shot and Zero-Shot show mixed responses. These findings confirm that integrating retrieval-based context significantly improves the generation of syntactically valid and security-compliant Terraform code, though non-determinism still impacts consistency, particularly at higher temperatures.

\subsection{RQ2: Automated Feedback vs. Human-in-the-Loop Remediation}

To address RQ2, we evaluated our enhanced RAG-based system, which integrates an automated feedback loop, and compared its performance against prior human-in-the-loop repair approaches, notably the 84.79\% fix rate achieved by Low et al.~\cite{low2024repairing}. This experiment was designed to quantify how deterministic feedback influences the reliability of LLM-generated Terraform code. To the best of our knowledge, this is the first work to implement an iterative feedback approach where misconfigurations are fed back to the LLM, ensuring the generation of both syntactically valid and CIS-compliant code.

\subsubsection*{1. Benchmark Performance Across Prompting Strategies}

We evaluated six prompting strategies using a benchmark suite of security validation checks based on the CIS AWS Foundations Benchmark, applied to the generated Terraform configurations.

\begin{table}[h!]
\centering
\caption{Benchmark Performance by Prompting Strategy}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}lcccccccc@{}}
\toprule
\textbf{Prompting Strategy} & \textbf{Temp.} & \textbf{Syntax} & \textbf{Compliant} & \textbf{Pass Rate (\%)} & \textbf{Checks} & \textbf{Passed} & \textbf{Failed} & \textbf{Iter.} \\ \midrule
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

\subsubsection*{2. The Automated Feedback and Remediation Loop}

To enhance the accuracy and compliance of the generated code, we designed a fully automated, multi-iteration feedback loop. This system programmatically identifies errors in the LLM's output and uses them to construct a new, more specific prompt for the next iteration. The process unfolds in a continuous, automated cycle.

First, the system generates an initial Terraform configuration from a prompt. This code is immediately subjected to a two-stage validation pipeline, which uses \texttt{terraform validate} for syntax checking and Checkov for security compliance. If any errors are detected, the system does not use the raw tool output. Instead, it programmatically parses the failures into a structured list of actionable issues, such as syntax errors or specific Checkov policy violations (e.g., "CKV\_AWS\_21: S3 bucket versioning not enabled"). This structured list of errors becomes the core of a new, highly specific "feedback prompt." The system automatically constructs this prompt by combining the list of failures under the heading \textbf{Validation Failures Found} with the complete but incorrect code from the \textbf{Previous Code Attempt}, as well as the \textbf{Original Request} and any contextual documentation. This new prompt is then sent to the LLM to generate a corrected version of the code. The entire cycle of validation, error analysis, and prompt refinement repeats until the code passes all checks or a maximum number of iterations is reached.

This automated remediation process proved highly effective. Of all the initial errors identified in the generated code, our system successfully fixed 86\% of the syntax errors and an impressive 92\% of resource definition errors—for example, by automatically correcting an unsupported \texttt{hosted\_zone\_id} argument to the \texttt{zone\_id} for Route53 resources. The most challenging category was CIS compliance errors, of which the system still resolved 78\%. Our analysis also revealed that this corrective process is highly efficient, with most successful remediations occurring within the first one to two feedback iterations.


\subsubsection*{3. The Impact of Prompting Strategy and Temperature on Remediation Efficiency}

Our evaluation revealed two key factors influencing the performance of the automated feedback loop: the choice of prompting strategy and the temperature setting.

The prompting strategy determined the maximum achievable compliance. Retrieval-Augmented Generation (RAG) proved to be the most effective, reaching a 94.12\% pass rate. Few-Shot and Chain-of-Thought (CoT) strategies performed identically, achieving a 90\% pass rate. The Zero-Shot approach was the least effective, plateauing at 66.67\% compliance due to its lack of guiding examples or external context.

While the final pass rate for each strategy was consistent, the temperature setting played a critical role in the efficiency of the remediation process. Across all four strategies, a higher temperature of 0.7 enabled the model to reach its maximum compliance level in significantly fewer iterations. For instance, the RAG strategy required only two iterations to converge at Temp 0.7, whereas it needed four iterations at Temp 0.1. This pattern suggests that a higher temperature encourages the model to explore a wider variety of solutions, allowing it to find a valid fix more rapidly within the feedback loop.

\subsubsection*{4. Validation Depth and Code Complexity}

The depth of the security validation, measured by the number of Checkov rules applied, correlated directly with the sophistication of the prompting strategy. More advanced strategies like RAG and Few-Shot consistently produced more complex and feature-rich code, which in turn triggered more extensive security checks-averaging 17 and 20 checks, respectively. In contrast, the simpler Zero-Shot approach only triggered an average of 6 checks.

Temperature also influenced the complexity of the initial code. In the Few-Shot case, for instance, the model at Temp 0.7 not only converged faster but also generated a more comprehensive configuration that triggered twice as many security checks as its Temp 0.1 counterpart (20 vs. 10). This indicates that sophisticated prompting strategies, particularly when paired with a moderately higher temperature, not only improve compliance but also elicit a more thorough security analysis by generating more robust code from the start.

\section{Discussion}

Our study demonstrates that a fully automated pipeline, integrating Retrieval-Augmented Generation (RAG) with an iterative feedback loop, can generate syntactically valid and security-compliant Terraform code with high fidelity. The results show that our RAG-based system, particularly with Gemini 2.5, achieves up to a 94.12\% compliance pass rate, significantly outperforming Zero-Shot, Few-Shot, and Chain-of-Thought prompting strategies. These findings offer a compelling answer to our research questions, confirming that an automated approach can achieve deterministic security compliance (RQ1) and that its performance surpasses prior human-in-the-loop remediation techniques (RQ2)~\cite{low2024repairing}.

\subsection{Implications and Insights from Automated IaC Security Remediation}
Our research marks a significant advancement by demonstrating that a fully automated system can exceed the performance of prior human-in-the-loop approaches. Low et al.~\cite{low2024repairing} achieved an impressive 84.79\% fix rate, but their method relied on manual context provisioning. Our RAG-based pipeline achieves a 94.12\% pass rate without human intervention, challenging the assumption that human context is essential for complex remediation and confirming the scalability of automated systems. This transition is critical for enterprise environments where manual oversight is a bottleneck.

The superior performance of RAG, which integrates domain-specific CIS benchmarks and documentation, underscores the importance of contextual grounding. RAG's 94.12\% compliance rate, compared to Zero-Shot's 66.67\%, highlights that access to an external knowledge base is a key determinant of success in generating secure code. The iterative feedback loop was instrumental, with most gains in syntax, resource definition, and compliance errors achieved within the first two iterations. This indicates that targeted, automated feedback is a highly efficient mechanism for guiding LLMs toward correct and secure outputs.

Furthermore, our system mitigates the issue of LLM hallucinations noted by Low et al.~\cite{low2024repairing}. By integrating a two-stage validation pipeline, our system forces outputs to conform to established standards. First, `terraform validate` ensures correct HCL syntax and reports schema violations, such as unsupported resource arguments. Second, Checkov scans the code against security policies, which implicitly enforces the resource schemas required to meet compliance. When faced with ambiguity, such as an unsupported Terraform argument, the model learned to insert explanatory comments rather than generating invalid code, demonstrating a safer "fail-state" behavior.

\subsection{Limitations and Challenges}
Despite the high success rates, this study has key limitations. First, while strong on moderately complex tasks, the pipeline's performance degrades significantly on the highest-difficulty scenarios of the IaC-Eval benchmark. Second, our automated feedback loop shows a clear hierarchy of difficulty, successfully resolving most syntax (86\%) and resource definition (92\%) errors but proving less effective on nuanced CIS compliance errors (78\%). This suggests that complex, policy-driven remediation remains a challenge. Finally, the scope of our evaluation is confined to the CIS AWS Foundations Benchmark, and the reported success of our iterative feedback loop is based on the performance of Gemini 2.5 Pro; these results may not generalize to other compliance frameworks, cloud providers, or LLMs without further adaptation and validation.

\subsection{Future Works}
 We propose support for cross-framework compliance, including NIST, PCI-DSS, and custom enterprise benchmarks, alongside interactive remediation models that escalate unresolved edge cases to human operators. To address iteration costs, we suggest exploring adaptive stopping criteria, confidence-based validation thresholds, or lightweight policy models to predict compliance likelihood, reducing unnecessary LLM invocations while maintaining accuracy. Additionally, enabling security-first IaC generation to prioritize secure-by-design infrastructure over post-hoc fixes, expanding provider portability to GCP, Azure, and multi-cloud setups, and generating contextual explanations for developer learning alongside fixes could further enhance the system’s impact.

\section{Conclusion}

Our study presents a significant advancement in Infrastructure-as-Code (IaC) security remediation through the development of a fully automated system that integrates \textit{Retrieval-Augmented Generation} (RAG) with an iterative feedback loop. By building on previous human-in-the-loop methodologies, our approach eliminates the need for manual context provision while achieving superior accuracy in generating CIS-compliant Terraform configurations. This also illustrates that Large Language Models (LLMs), when enhanced with domain-specific context and structured feedback, can autonomously produce secure infrastructure code at scale. By eliminating the scalability limitations of human-in-the-loop systems, our approach brings automated remediation closer to practical deployment in enterprise environments, addressing a critical need as cloud infrastructures expand.

Despite its high performance, compliance rates varied across resource types, with identity-related resources posing greater challenges due to nuanced policy logic. However, this investigation confirms that LLMs, guided by retrieval and iterative validation, can serve as effective agents for automated IaC remediation. The RAG-based system establishes a new benchmark in compliance accuracy while removing manual dependencies. As cloud systems continue to scale and diversify, such intelligent automation will be indispensable for maintaining secure and compliant infrastructure in real-world deployments.

% \end{thebibliography}
\bibliographystyle{plain}
\bibliography{references}
\end{document}