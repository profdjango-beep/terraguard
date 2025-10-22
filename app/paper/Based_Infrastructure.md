## Optimizing Service Deployments With NLP Based Infrastructure Code Generation -  An Automation Framework

Hariharan Ragothaman athenahealth, Inc. Berlin, MA 01503 USA hariharanragothaman@ieee.org; hariharanragothaman@gmail.com

Saai Krishnan Udayakumar Salesforce, Inc. Lynnwood, WA 98036 USA saaikrishnanudayakumar@ieee.org; saaikrishnan02@gmail.com

Abstract -In this paper we discuss how we combine natural language  processing  (NLP)  techniques  and  infrastructure  as code  (IaC)  tools  like  Terraform;  to  build  a  framework  that converts natural language queries into Terraform code, enabling users to generate multi-cloud infrastructure configurations. We detail the construction of the NLP engine, the implementation for benchmarking various context-aware models, and the validation and execution of code, which leads to the integration of the model with  DevSecOps  pipelines.  For  benchmarking,  we  test  models such as RoBERTa, GPT-4, T5 and Llama on their performance in terms of accuracy, latency and capacity to translate complex infrastructure requirements given as conversational queries into deployable terraform configuration. On one hand, this framework enhances the accessibility and efficiency of writing Terraform code (TF-code), while on the other, it results in a 73% reduction in the overall time required to bring a service from development to production deployment, relative to comparable efforts  performed  through  manual  processes.  This  modularity allows the entire framework to be customized and integrated into larger systems, especially in a DevSecOps  context  where flexibility and  extensibility are crucial. Finally, the  paper provides  both  technical  insights  and  practical  benchmarks, offering a comprehensive solution for organizations seeking to optimize  cloud  service  deployment  pipelines  using  advanced NLP techniques.

KeywordsNatural Language Processing (NLP), Infrastructure  as  Code  (IaC),  Terraform,  Context-Aware  NLP Models, DevSecOps Pipelines, Cloud Provisioning

## I. INTRODUCTION

In  the  contemporary  cloud  computing  environment,  the deployment  and  management  of  infrastructure  have  grown intricate, necessitating specific technical proficiency. Although  Terraform  and  other  Infrastructure  as  Code  (IaC) tools  have  transformed infrastructure provisioning by letting settings be defined and controlled via code, their steep learning curve  can  cause  delays  in  development  pipelines,  therefore impairing organizational agility.

Natural  language  processing  (NLP)  has  advanced  to produce complex language models competent of comprehending  and  producing  human-like  prose.  Models including  GPT-4,  RoBERTa,  T5,  and  Llama  have  shown amazing natural language query interpretation accuracy. This offers a chance to close the difference between sophisticated IaC tools  and consumers with different  degrees of  technical knowledge.

This study presents a novel framework that combines NLP approaches  with  IaC  tools  to  transform  natural  language queries into deployable Terraform configurations. The framework democratizes infrastructure management by enabling users to articulate infrastructure requirements in plain English, thereby substantially decreasing the time from development to production deployment. Our approach focuses on  the  optimization  of  the  IaC  generation  process,  thereby resulting  in  a  73%  reduction  in  deployment  time  when compared with conventional manual methods.

We evaluate our framework's effectiveness by comparing it  with  leading  NLP  models-GPT-4,  RoBERTa,  T5,  and Llama-assessing  their  precision,  latency,  and  ability to handle complex infrastructure queries. A reaction time analysis demonstrates substantial efficiency improvements of our  NLP-driven  automation  over  manual  Infrastructure  as Code (IaC) development. Diagrams and figures illustrate the comprehensive  process,  optimization  opportunities,  model performance comparisons, and response times between humans  and automation.  By integrating advanced  NLP approaches  with  IaC  tools,  our  system  reduces  barriers  to infrastructure  management,  making  it  accessible  to  those without extensive technical skills, which expedites deployment processes and enhances interdisciplinary collaboration.  The  juxtaposition  of  human  execution  with NLP-driven automation confirms the efficiency gains of our methodology, promoting more effective and inclusive infrastructure management practices.

## II. RELATED WORK

In  the  broader  context  of  using  LLM's  for  automating infrastructure as code, papers[1] highlight the benefits of using LLMs for IaC automation, including the reduction of manual errors, improved deployment speed, and increased consistency.  Research  shows  that  models  like  Codex  and LLaMA, when fine-tuned on code-specific data, can significantly enhance code generation accuracy, but they still face challenges related to understanding complex infrastructure configurations.

Other  works  [2][3][4][5][6][7]  discuss  the  application of  LLMs  beyond  code  generation,  where  they  are  used  for static code analysis and identifying security vulnerabilities in IaC scripts. These models assist in creating not only functional infrastructure  but  also  secure  and  efficient  configurations, thereby streamlining both development and security processes. However, most existing works are primarily focused on the general code synthesis capabilities of LLMs or their security applications, leaving gaps in real-time infrastructure automation and benchmarking of NLP models for performance in deployment settings.

Our paper differentiates itself by focusing specifically on optimizing service bring-up time using NLP-based Terraform

Fig. 1. Block diagram illustrating the different stages of the Natural Language Processing based automation framework

<!-- image -->

code generation, a task that is both practical and time-critical for cloud environments. While prior works focus on static code generation or security analysis, our research dives into benchmarking context-aware LLMs for their efficiency in realworld  infrastructure  deployment  scenarios.  Moreover,  we explore  the  modular  and  scalable  nature  of  our  NLP-driven system, providing a framework that can adapt to multi-cloud environments and integrate directly into DevSecOps pipelines, which is an area that has been underexplored in the surveyed literature.

- 'Provision  a  Kubernetes  cluster  on  Google  Cloud Platform with three nodes and enable network policy enforcement'

## III. SYSTEM ARCHITECTURE

The framework operates through several essential stages: user queries are received via a REST client (1) and processed by a REST API acting as an NLP engine with pre-trained Large Language  Models  (LLMs)  like  GPT-4,  RoBERTa,  T5,  and Llama (2, 3) to generate Terraform code. The generated code undergoes syntactical validation (4), and error handling mechanisms provide feedback loops for reprocessing inputs if necessary (5). Validated code is submitted as a Pull Request for  manual  review  within  a  GitOps  workflow  (6).  Upon approval, a Jenkins Continuous Integration pipeline is triggered  for  further  processing  (7),  where  security  artifacts like  build  information  and  a  Software  Bill  of  Materials (SBOM) are generated to evaluate vulnerabilities (8). Outputs are stored in a container registry (9). Deployment orchestration is  managed  using  ArgoCD  and  Kubernetes  to  provision  the infrastructure (10), with Terraform applying the plan to deploy resources  and  maintaining  the  state  accordingly  (11).  The following  sections  delve  deeper  into  each  of  these  stages, detailing the processes, technologies, and methodologies employed. The modular framework while allowing the components to evolve independently, improve scalability and maintainability  does  not  impact  the  system  in  any  manner whatsoever.

## A. Data Input and REST Client

We  created  a  dataset  that  includes  a  variety  of  natural language user queries that request infrastructure provisioning for the objectives of this study. The complexity of these queries is varied and they are designed to reflect real-world scenarios, encompassing a variety of cloud services and configurations. Some examples are:

- 'Deploy a load balancer and auto-scaling groups for a scalable  web  application  on  Amazon  Web  Services (AWS) in the us-west-2  region. Ensure  adherence  to best security measures'
- 'Set  up  a  virtual  machine  on  Azure  in  the  us-east-2 region with standard security configurations and attach a persistent disk'

A REST client feeds these questions into the system, which formats user natural language input into HTTP requests fit for distribution to the REST API. The communication protocol is handled  by  the  REST  client,  which  sends  requests  over  the network to the API endpoint and waits for results. It can be implemented  as  a  basic  script,  a  command-line  tool,  or  a graphical user interface program, depending on the requirements and target audience. Simple Python scripts were used for dataset inputs and a postman client for user driven testing for this work.

## B. REST API and NLP Engine

The REST API serves as our system's entry point and is built with FastAPI, a modern, high-performance web framework  for  creating  APIs  with  Python  3.7+  that  uses standard Python type hints. To ensure scalability and stability, the API is hosted on an AWS EC2 instance and protected by an AWS Load Balancer. This configuration allows the system to handle a large number of incoming requests while maintaining low latency and high availability.

Following  a  request  from  the  REST  client,  the  API executes numerous actions:

- 1) Request Parsing: It extracts the user's query from the incoming JSON payload.
- 2) UUID Generation: A  Universally Unique Identifier (UUID)  is  generated  to  facilitate  traceability  and debugging  by  tracing  the  request  throughout  the system.
- 3) Acknowledgment  Response: The  API  returns  a  202 Accepted  HTTP  status  code  accompanied  by  the UUID, signifying that the request has been accepted for processing.
- 4) Request  Processing: The  API  initiates  the  request processing  procedure  by  triggering  the  NLP  engine component to address the user query.

Error handling and logging procedures are established to capture and document any difficulties arising during processing, so that anomalies can be discovered and resolved swiftly.

## C. REST API and NLP Engine

The  NLP  engine  is the primary component  that is responsible for the translation of natural language user queries into Terraform code. It interfaces with a variety of pre-trained Large Language Models (LLMs), including GPT-4, RoBERTa,  T5,  and  Llama.  These  models  are  accessible through their respective REST APIs and are hosted externally.

## a) Benchmarking Approach

Our framework is intended to evaluate the performance of each LLM.  Each  model  undergoes  the  identical  set  of processes individually to:

- Assess  Accuracy: Evaluate  the  precision  with which  each  model  converts  queries  into  legal Terraform code.
- Assess Latency: Document the duration required by each model to process inquiries and produce responses.
- Evaluate  Complexity  Management: Assess  the capacity  of  each  model  to  process  queries  of differing complexity.

## b) Model Interaction Workflow

For each LLM, the subsequent workflow is implemented:

- 1) Direct Query Transmission: The user query received from the REST API is sent directly to the LLM's REST API, with no extra preprocessing or query preparation. This technique ensures that the evaluation focuses on the models' innate ability to read and process natural language queries in their current state.
- 2) API Invocation: An HTTP request is directed to the LLM's  REST  API  endpoint,  transmitting  the  user query in the specified format. Standard parameters are employed, and no special configurations are implemented on  the  models,  which  retain  their  pretrained condition without fine-tuning.
- 3) Response Handling: Upon receipt of the data from the LLM,  the  system  extracts  the  produced  Terraform code. Response times and error messages are documented  for  benchmarking  purposes.  This  data collection is essential for assessing the performance of each model across multiple measures and for pinpointing potential areas for enhancement.

By submitting the input directly without query preparation, we  evaluate  the  unrefined  capabilities  of  the  pre-trained models in managing natural language infrastructure queries.

## D. Terraform Code Validation

Every LLM generates a Terraform code that goes through a validation process to guarantee it is syntactically accurate and Terraform can run it successfully. The command to validate Terraform correctness checks for the syntax errors or irregularities.  This  command  is  in-built  without  having  to make other remote calls or significant systemic changes while maintaining proper  structure  and  adherence  to  Terraform language  standards.  The  output  is  examined  to  ascertain whether the code passes validation. If the validation output is observed to be unsuccessful, the errors reported are captured for further analysis. We log the validation results-including any error warnings. Understanding typical problems that might develop in the code produced by several LLMs  and troubleshooting depend on this knowledge.

## a) Significance of Verification

The  validation  stage  is  vital  since,  even  if  the  LLM produces  contextually  relevant  code,  it  may  still  include grammatical mistakes that would stop Terraform from running it. Including terraform validate into our process would help us to  identify  such  problems  early  in  the  process,  therefore improving the system's dependability and lowering the possibility of failures during the deployment phase.

## E. Error Recovery and Feedback Loops

To  handle  validation  failures,  the  system  employs  an automatic  feedback  loop.  If  validation  fails,  the  same  input query is resent to the LLM API, leveraging the probabilistic nature of LLMs to potentially generate a different and more accurate response on subsequent attempts. This retry mechanism is limited to five attempts per query per model to avoid  infinite  loops  and  ensure  timely  resolution.  The  input query remains consistent across retries to isolate the variability of the LLM's responses without introducing other factors. Each validation attempt is recorded along with the results and error messages, providing valuable data for analyzing model performance and identifying frequent errors. If the code passes validation on any of  these  attempts,  it  proceeds  through  the pipeline; if it still fails after five attempts, the process for that model is terminated, and the failure is documented in an error log for further study.

## F. GitOps Integration and Code Review

Once the Terraform code has passed validation, it is added to  a  GitOps  workflow  for  manual  code  review.  A  GitOps repository  is  established  for  code  submissions,  and  each validated Terraform code snippet is saved as a separate file called with the UUID for traceability. Every contribution will have its own new branch, and a Pull Request (PR) is opened against the main/develop branch for each code file adhering to Software Development Life Cycle Standards and Processes. The aim of the review process is to ensure that the code fits the intended infrastructure and system requirements while following the organizational norms and standards, and does not create potential security risks. Reviewers can give feedback, suggest  modifications,  or  approve  the  PR.  If  the  PR  is approved, it is merged into the main branch, which initiates downstream  steps  in  the  pipeline.  If  the  PR  is  denied,  a feedback loop starts.

## a) Feedback Loop on Rejection

If the code does not satisfy the specified requirements, the PR is closed, and the system triggers a feedback loop similar to that used for validation failures. The PR closures  is set up to automatically access the NLP engine's REST API using the same  input  query  via  GitHub  Actions.  This  step  can  be repeated  up  to  five  times,  with  each  subsequent  attempt potentially resulting in a different co de from the LLM. The system promises that the code not only succeeds syntactical validation, but also meets human expectations and organizational needs with this manual evaluation.

## G. Continuous Integration with Jenkins

Upon merging the PR into the main branch, the Jenkinscoordinated Continuous Integration (CI) workflow is triggered via  webhooks,  automating  tasks  to  prepare  the  code  for deployment. Jenkins checks out the latest code and proceeds through several stages: it executes terraform plan to preview infrastructure changes, capturing the plan output for later use; it collects build metadata such as commit hash, author, build timestamp, and environment details, compiling this information  into structured  JSON  files  for auditing  and compliance  purposes;  and  it  generates  a  Software  Bill  of Materials  (SBOM)  using  CycloneDX  based  on  the  build information  and  Terraform  code  dependencies,  providing  a comprehensive  catalog  of  components  to  ensure  licensing compliance and identify known vulnerabilities. All artifactsthe Terraform plan, build information JSON, and SBOM-are securely stored in an artifact repository with proper versioning and tagging to facilitate retracing and tracking.

## H. Build Information and SBOM Generation

Build metadata and SBOM or software bill of materials are essential for enhancing the security, compliance, and transparency of our system. After applying a Terraform plan, such build metadata as commit hashes, the author, build time, and environment are created in the Jenkins CI pipeline. This information is encoded using a structured outline in a JSON file. This allows for audit, debug and trace of the data in the course of deployment. Following Cyclone DX specifications,

the SBOM details all the components used in the writing of the Terraform  code  as  well  as  dependencies,  modules,  versions and providers such as AWS or Azure which were referenced. This generates better security automatically since the SBOM identifies potentially vulnerable components and at the same time  ensuring  compliance  with  regulations  such  as  GDPR which advocates for transparency in the software supply chain. Consequently,  build  metadata  and  SBOM  generation  and lifecycle  in  CI  workflow  facilitates  secure,  compliant  and traceable deployment strategies.

## I. Artifact Storage

The system validates Terraform code, capturing any errors in failed validations for analysis. Once the build information, SBOM, and Terraform plan are generated, they are saved in a secure artifact repository, ensuring consistency, reliability, and accessibility  for  deployment.  Each  artifact  is  tagged  with  a unique UUID, commit hash, and CI build number, enabling traceability and ease of retrieval through the pipeline. Automated  API  access  allows  downstream  tools  to  retrieve artifacts  without  manual  intervention,  enhancing  operational efficiency.  This  secure,  versioned  repository  of  validated artifacts supports consistent deployments, facilitates rollbacks, and improves reproducibility in the deployment process.

## J. Deployment Orchestration

Deployment orchestrating guarantees effective application of approved Terraform code to provide the intended infrastructure.  Specifically  with  reference  to  the  Terraform plan, build information, and SBOM files, a webhook listener tracks the artifact repository for new or updated artifacts from successful  builds  and  sets  off  the  deployment  process  upon detection. By building a Custom Resource Definition (CRD) file,  the  deployment  orchestrator  arranges  these  assets  in GitOps standards. Based on the Terraform code produced by the  LLM,  this  YAML  file  includes  the  Terraform  plan, deployment restrictions, and metadata thereby specifying the desired state of the infrastructure. The CRD is deployed to a distinct GitOps repository. Version control of CRD deployment configurations enables rollbacks, and provide an audit  trail  for  compliance  and  governance  where  Git  is  the source of truth for the intended state. Separating the deployment  repository  from  the  code  repository follows GitOps  and  DevOps  best  standards  to  provide  independent management  of  changes  to  deployment  configurations.  All told,  CRD  generation  and  management  links  the  Terraform code  generating  and  infrastructure  provisioning  elements. Following industry standards by automating the CRD lifecycle helps  us  to  keep  the  intended  state  of  the  system  constant, repeatable, and auditable.

## K. Infrastructure Provisioning

Integrating ArgoCD with Kubernetes enables infrastructure  provisioning  by  continuously  reconciling  the desired  state  from  the  GitOps  repository  with  the  cluster's current  state.  When  discrepancies-such  as  a  new  Custom Resource Definition (CRD)-are detected, ArgoCD synchronizes the cluster accordingly. It initiates a Kubernetes pod  configured  to  handle  Terraform  deployment,  where  the Terraform controller runs terraform apply using the provided plan. The controller securely interacts with designated cloud providers  (e.g.,  AWS,  Azure,  GCP)  using  the  necessary credentials and environment variables, provisioning the required infrastructure resources.

Terraform's  infrastructure  provisioning  critically  depends  on state management. The Terraform state file tracks resources, their configurations, and relationships. To maintain consistency and enhance collaboration, the state file is stored on  a  remote  backend-in  this  case,  AWS  DynamoDB. Locking  mechanisms  implemented  via  DynamoDB  prevent race  conditions  and  ensure  data  integrity  during  concurrent operations.

## IV. EXPERIMENTAL SETUP AND RESULTS

## A. NLP Model Benchmarking

We performed a large series of tests spanning four main pre-trained NLP models-GPT-4, RoBERTa, T5, and Llama-to assess the efficacy of our architecture. To ascertain their  capacity  to  produce  correct  and  deployable  Terraform code, these models were tested on a dataset of infrastructure searches spanning simple to complicated.

## a) Query Types and Datasets

The dataset comprised ten thousand separate infrastructure requests.  Three  categories  were  created  from  these  requests depending on their intricacy

- Questions involving a single resource or a basic infrastructure configuration call for a straightforward approach. Example: "Make a VM in AWS us-west-1"
- Questions  requiring  more  than  one  resource  or cloud services with dependencies call for intermediate infrastructure. Example: 'Deploy an EC2 instance and attach an S3 bucket for storage'
- Complex  Multi-Cloud:  Queries  that  span  over numerous cloud providers or non-trivial dependencies  such as  VPC  configurations,  load balancers, and cross-provider security rules. Example: 'Host a Kubernetes cluster in GCP with shared networking to AWS EC2, and ensure high availability'

## b) Evaluation Metrics

We evaluated each model using the following metrics:

Accuracy :  The  Terraform configurations generated that were syntactically exact and be along the lines of the user's infrastructure needs without requiring any additional changes in proportion compared to the total number of queries.

Latency :  The  time  delay  or  how  swiftly    a  model transforms a  user input query into Terraform code.

Iteration  Count  for  Error  Recovery: The  number  of iterations needed to repair incorrect setups and produce a valid output via the feedback loop.

## c) Benchmarking Results

TABLE I. SUCCESS RATE (FIRST-PASS ACCURACY WITHOUT FEEDBACK)

|               | Large Language Models (LLMs)   | Large Language Models (LLMs)   | Large Language Models (LLMs)   | Large Language Models (LLMs)   |
|---------------|--------------------------------|--------------------------------|--------------------------------|--------------------------------|
| Sample Size   | GPT-4o                         | RoBERTa                        | T5                             | Llama                          |
| 10000 samples | 92%                            | 85%                            | 80%                            | 75%                            |

<!-- image -->

RoBERTa  and  GPT-4  outperform  the  others,  achieving success  rates.  The  other  context  aware  models  have  lower success rates staying below 80% average

TABLE II. LATENCY (AVERAGE TIME IN SECONDS TO GENERATE TERRAFORM CODE)

|               | Large Language Models (LLMs)   | Large Language Models (LLMs)   | Large Language Models (LLMs)   | Large Language Models (LLMs)   |
|---------------|--------------------------------|--------------------------------|--------------------------------|--------------------------------|
| Sample Size   | GPT-4o                         | RoBERTa                        | T5                             | Llama                          |
| 10000 samples | 1.8 secs                       | 3.2 secs                       | 4.5 secs                       | 5.0 secs                       |

In  this  GPT-4  maintains  a  consistently  low  and  stable response  time.  RoBERTa  has  a  slightly  higher  but  stable response  time  compared  to  GPT-4.  T5  and  LLaMA  exhibit fluctuating  response  times,  while  LLaMA  is  particularly unstable and higher in terms of time taken.

<!-- image -->

Average Response Time of Context-Aware Models

Hodels

<!-- image -->

TABLE III. ITERATION COUNT FOR ERROR RECOVERY (AVERAGE NUMBER OF FEEDBACK ITERATIONS REQUIRED)

|               | Large Language Models (LLMs)   | Large Language Models (LLMs)   | Large Language Models (LLMs)   | Large Language Models (LLMs)   |
|---------------|--------------------------------|--------------------------------|--------------------------------|--------------------------------|
| Sample Size   | GPT-4o                         | RoBERTa                        | T5                             | Llama                          |
| 10000 samples | 2                              | 3                              | 4                              | 3                              |

## B. Human vs NLP Code Generation Time

In  order  to  analyze  the  effectiveness  of  our  NLP  based framework, we contrasted human-generated Infrastructure as Code (IaC) with machine-generated IaC.

## a) Experimental Setup

- Human Baseline: Experienced infrastructure engineers  were  assigned  the  responsibility  of manually producing Terraform code from a subset of the 500 queries, while also documenting the time required to write and validate the code.
- NLP System: The identical queries were submitted  into  the  NLP  system,  assessing  the duration from  query  submission  to  the  final approved Terraform code.

## b) Human Workflow Time Calculation

The total duration ( T Human) required for the generation of validated and approved Infrastructure as Code (IaC) inside the human workflow can be articulated as the aggregate of the time expended in each of the subsequent steps:

- Writing IaC  Code  Manually  ( T Write): The amount of time a human engineer spends writing IaC code.
- Initial  Validation  ( T Validate): The  time  spent validating the code with tools such as terraform validate.
- Code  Review  ( T Review): The  duration  of  time required for peers to evaluate the code.
- Error Correction ( T ErrorFix): The time taken to fix any issues found during validation or review.
- Deployment ( T Deploy): The time taken to deploy the validated code to the infrastructure.

The total time for the human workflow is:

<!-- formula-not-decoded -->

## c) NLP Workflow Time Calculation

In the NLP workflow, the total time taken ( T NLP) involves different steps:

- Processing  Natural  Language  Query    ( T Process ): The  amount  of  time  the  NLP  engine  takes  to process the user's query and generate IaC code.
- Validation  Loop  ( T ValidateLoop):  The  cumulative time  spent  validating  the  code  and  retrying  if validation fails.
- Code  Review  ( T Review):  Similar  to  the  human workflow, the time taken for code review.
- Error  Correction  ( T ErrorFix):  Time  taken  to  fix issues,  which  may  be  shorter  due  to  automated corrections.
- Deployment ( T Deploy):  The  time  taken  to  deploy the validated code.

The total time for the NLP workflow is:

<!-- formula-not-decoded -->

## d) Breakdown of TValidateLoop

Since  the  NLP-generated  code  may  require  multiple validation attempts due to potential errors, T ValidateLoop ,  in (2), can be expressed as:

<!-- formula-not-decoded -->

- N Attempts:  Number of validation attempts (up to a maximum, say 5).
- T Resend: Time taken to resend the query to the NLP engine after a validation failure.

## e) Comparative Analysis

To  compare  the  two  workflows,  we  can  analyze  the difference in total time, using (1) and (2):

<!-- formula-not-decoded -->

Substituting the expressions for T Human and T NLP in (4), and simplifying by cancelling out common terms ( T ErrorFix , T Review , T Deploy), we get:

<!-- formula-not-decoded -->

Based on (5),

- If Δ T &gt; 0 : The NLP workflow is faster than the human workflow.
- If Δ T &lt; 0 : The human workflow is faster.
- f) Factors Influencing the Time Difference
- Time to Write Code ( T Write ):
- o Depends on the complexity of the infrastructure and the engineer's expertise.
- o Generally longer for complex configurations.
- Time for NLP Processing ( T Process ):
- o Influenced  by  the  performance  of  the NLP engine and the complexity of the query.
- o Typically  shorter  than  manual  coding time  but  may  increase  with  complex queries.
- Validation Attempts ( N Attempts ):
- o A higher number of attempts increases T ValidateLoop .
- o Efficient NLP models reduce the number of required attempts.
- Resend Time ( T Resend ):
- o Time taken to resend the query after a validation failure.
- o May include minimal processing time.

g) Results

Average Time Taken for Code Generation:

- Human: 100  minutes  per  query  (for  complex queries involving multi-cloud setups)
- NLP  System: 27  minutes  per  query  (including validation and feedback loops)

Percentage  Time  Reduction:  73%  reduction  in  time  for NLP-generated  Terraform code versus manually created configurations.

<!-- image -->

Complex Query Index

V. CHALLENGES AND FUTURE WORK

Although the proposed framework Although the proposed framework  efficiently  automates  the  conversion  of  natural language  queries  into  cloud  architecture  using  Terraform, issues  remain  regarding  scalability  and  correctness.  Relying solely on pre-trained Large Language Models (LLMs) without fine-tuning  can  lead  to  errors  when  interpreting  complex  or ambiguous user inquiries, resulting in Terraform code that may not align with user intent. Dependence on hand-reviewed code introduces bottlenecks in high-demand environments, affecting timely deployments. Future efforts aim to overcome these  challenges  by  optimizing  LLMs  with  domain-specific data  to  enhance  understanding  of  infrastructure  terminology and reduce code  generation errors.  Improved  error  handling can  leverage  validation  feedback  to  offer  suggestions  or recommendations, while query preprocessing can standardize and clarify user inputs to reduce ambiguity. Automating code reviews using policy enforcement tools can reduce reliance on manual procedures, accelerate approvals, and maintain security and compliance standards. Implementing asynchronous processing in the REST API and NLP engine will  improve  scalability  and  responsiveness,  enabling  the system to handle increased loads without performance degradation. These enhancements will transform the framework  into  a  stronger  and  more  flexible  solution  that simplifies infrastructure provisioning while enhancing security,  compliance,  and  operational  efficiency,  making  it more valuable and accessible to a wider range of companies for effective and secure cloud infrastructure management.

## VI. CONCLUSION

NLP  models  can  definitely  be  finetuned  to  effectively generate  terraform-code,  but  benefit  a  lot  from  domainspecific training. The benchmarking reveals that the different models  offer  trade-offs  between  accuracy  and  performance, with larger models excelling in code-generation but requiring more resources.

The modular framework (or) system allows for customization and scalability, making it adaptable to different cloud  environments.  Automation  significantly  reduces  the service-bring-up time eliminating manual coding steps (human effort), thus driving faster service deployments. Furthermore, this  automation  framework  democratizes  the  infrastructure deployment,  allowing  anyone  to  deploy  as  needed;  while choosing the cloud models as appropriate.  Future research can focus  on  handling  and  training  context  aware  models  on complex queries and optimizing infrastructure deployments.

## REFERENCES

- [1] Srivatsa, K. G., Mukhopadhyay, S., Katrapati, G., &amp; Shrivastava, M. (2023). Survey  of  using  Large  Language  Models  for  Generating Infrastructure  as  Code .  Language  Technologies  Research  Center, KCIS, IIIT Hyderabad, India; Tejas Networks Ltd., Bangalore, India.
- [2] Thibault, C., &amp; Aubertin, M. (2023). Exploring the Application of LLM in Infrastructure as Code . ENS Rennes, SCC France. arXiv:2309.01456v2 [cs.CL].
- [3] C. Spiess, D. Gros, A. Alipour, K. S. Pai, S. Jha, M. Pradel, P. Devanbu, M. R. I. Rabin, and T. Ahmed, "Calibration and correctness of language models for code," arXiv , 21 Aug 2024. [Online]. Available: https://arxiv.org/abs/2402.02047
- [4] T. Ahmed, C. Bird, P. Devanbu, and S. Chakraborty, "Studying LLM performance  on  closed-  and  open-source  data," arXiv ,  23  Feb  2024. [Online]. Available: https://arxiv.org/abs/2402.15100
- [5] C. White, S. Dooley, M. Roberts, A. Pal, B. Feuer, S. Jain, R. ShwartzZiv, N. Jain, K. Saifullah, S. Naidu, C. Hegde, Y. LeCun, T. Goldstein, W.  Neiswanger,  and  M.  Goldblum,  "LiveBench:  A  challenging, contamination-free  LLM  benchmark," arXiv ,  27  Jun  2024.  [Online]. Available: https://arxiv.org/abs/2406.19314
- [6] E.  Francis,  "Infrastructure  as  code:  Everything  you  need  to  know," 2018. [Online]. Available: [URL if available]. Accessed: Aug. 10, 2023.
- [7] S. Pujar, L. Buratti, X. Guo, N. Dupuis, B. Lewis, S. Suneja, A. Sood, G. Nalawade, M. Jones, A. Morari, et al. , "Automated code generation for  information  technology  tasks  in  YAML  through  large  language models," arXiv preprint , arXiv:2305.02783, 2023. [Online]. Available: https://arxiv.org/abs/2305.02783