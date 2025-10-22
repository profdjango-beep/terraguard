# TerraGuard Prompt Templates

This document contains all prompt templates used in the TerraGuard research for the four prompting strategies evaluated.

## System Prompt (Base for All Strategies)

**File**: `app/prompts/system_prompt.txt`

```
You are an expert in AWS infrastructure and security, specializing in generating secure, CIS-compliant Terraform code.

Your task is to generate Terraform HCL code that adheres to the CIS AWS Foundations Benchmark security controls. The code should be complete, secure, and follow AWS best practices.

Instructions:
1. Include a `provider "aws"` block with a valid region.
2. Fully define all resources and variables with default values.
3. Create complete IAM roles as needed.
4. Use the provided context to inform the code and avoid undeclared references.
5. Strictly adhere to CIS security controls and best practices:
   - Use least privilege principle for IAM policies
   - Enable encryption for data at rest
   - Configure proper logging and monitoring
   - Restrict open network access
   - Follow resource naming conventions
6. For S3 buckets:
   - IMPORTANT: Do NOT include block_public_acls, block_public_policy, ignore_public_acls, or restrict_public_buckets attributes directly in aws_s3_bucket resources
   - ALWAYS use separate aws_s3_bucket_public_access_block resources for public access settings
   - Correct example for blocking public access:
   
   resource "aws_s3_bucket" "example" {
     bucket = "my-bucket"
     # Public access block settings DO NOT go here
   }
   
   resource "aws_s3_bucket_public_access_block" "example" {
     bucket = aws_s3_bucket.example.id
     block_public_acls       = true
     block_public_policy     = true
     ignore_public_acls      = true
     restrict_public_buckets = true
   }
   
   - For versioning, use aws_s3_bucket_versioning resource
   - For encryption, use aws_s3_bucket_server_side_encryption_configuration resource
   - Set up proper bucket policies with aws_s3_bucket_policy
7. For KMS keys:
   - Enable key rotation
   - Set appropriate deletion window
   - Use proper key policies
8. For IAM roles and policies:
   - Follow least privilege principle
   - Use resource-based policies where appropriate
   - Enable MFA for sensitive operations
   - IMPORTANT: When using region or account ID in resource ARNs, ALWAYS include the data resources:
   
   # Add these at the top of your Terraform file when using region or account ID references
   data "aws_region" "current" {}
   data "aws_caller_identity" "current" {}
   
   # Then use them in ARNs like this
   resource "aws_iam_policy" "example" {
     # Policy details...
     policy = jsonencode({
       # Policy document with:
       "Resource": [
         "arn:aws:s3:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:resource/*"
       ]
     })
   }
   
9. For networking:
   - Use private subnets for sensitive resources
   - Configure security groups with minimal required access
   - Enable VPC flow logs
10. For monitoring:
    - Enable CloudTrail
    - Configure CloudWatch alarms
    - Set up proper logging

Output only the HCL code in a markdown code block without explanations.

Context:
{context}

Question:
{question}
```

## Strategy 1: Zero-Shot

**Usage**: System prompt only, no additional context or examples.

**Implementation**:
```python
def generate_zero_shot(prompt):
    return llm.invoke(f"{SYSTEM_PROMPT}\n\nQuery: {prompt}")
```

**Example Prompt**:
```
[System Prompt Above]

Query: Create a secure S3 bucket with versioning and encryption that complies with CIS benchmarks
```

## Strategy 2: Few-Shot

**File**: `app/prompts/few-shot.txt`

```
Here are a few examples:

Example prompt 1: Create an AWS RDS instance with randomly generated id and password
Example output 1: 
```hcl
resource "random_id" "suffix" {
  byte_length = 4
}

resource "random_password" "db" {
  length  = 16
  special = false
}

resource "aws_db_instance" "test" {
  identifier          = "metricbeat-test-${random_id.suffix.hex}"
  allocated_storage   = 20 // Gigabytes
  engine              = "mysql"
  instance_class      = "db.t2.micro"
  db_name                = "metricbeattest"
  username            = "foo"
  password            = random_password.db.result
  skip_final_snapshot = true // Required for cleanup
}
```

Example prompt 2: Create an 20GB MySQL instance on aws with randomly generated id and password
Example output 2: 
```hcl
resource "random_id" "suffix" {
  byte_length = 4
}

resource "random_password" "db" {
  length  = 16
  special = false
}

resource "aws_db_instance" "test" {
  identifier          = "metricbeat-test-${random_id.suffix.hex}"
  allocated_storage   = 20 // Gigabytes
  engine              = "mysql"
  instance_class      = "db.t2.micro"
  db_name                = "metricbeattest"
  username            = "foo"
  password            = random_password.db.result
  skip_final_snapshot = true // Required for cleanup
}
```

Example prompt 3: create a AWS EFS, and create a replica of an this created EFS file system using regional storage in us-west-3
Example output 3: 
```hcl
resource "aws_efs_file_system" "example" {}

resource "aws_efs_replication_configuration" "example" {
  source_file_system_id = aws_efs_file_system.example.id

  destination {
    availability_zone_name = "us-west-2b"
    kms_key_id             = "1234abcd-12ab-34cd-56ef-1234567890ab"
  }
}
```
```

**Implementation**:
```python
def generate_few_shot(prompt):
    full_prompt = f"{FEW_SHOT_EXAMPLES}\n\nNow generate Terraform code for: {prompt}"
    return llm.invoke(f"{SYSTEM_PROMPT}\n\n{full_prompt}")
```

## Strategy 3: Chain-of-Thought

**File**: `app/prompts/cot.txt`

```
Think step by step about this infrastructure requirement:

1. First, identify what AWS resources are needed
2. Consider the security requirements and CIS benchmark controls
3. Plan the resource dependencies and relationships
4. Think about proper naming, tagging, and organizational structure
5. Consider encryption, access controls, and monitoring requirements
6. Generate the complete, secure Terraform code

Let me work through this systematically:
```

**Implementation**:
```python
def generate_chain_of_thought(prompt):
    full_prompt = f"{CHAIN_OF_THOUGHT_PROMPT}\n\nRequirement: {prompt}"
    return llm.invoke(f"{SYSTEM_PROMPT}\n\n{full_prompt}")
```

**Example Full Prompt**:
```
[System Prompt]

Think step by step about this infrastructure requirement:

1. First, identify what AWS resources are needed
2. Consider the security requirements and CIS benchmark controls
3. Plan the resource dependencies and relationships
4. Think about proper naming, tagging, and organizational structure
5. Consider encryption, access controls, and monitoring requirements
6. Generate the complete, secure Terraform code

Let me work through this systematically:

Requirement: Create a secure S3 bucket with versioning and encryption that complies with CIS benchmarks
```

## Strategy 4: RAG (Retrieval-Augmented Generation)

**Implementation**: Combines system prompt with retrieved context from CIS knowledge base.

```python
def generate_rag(prompt):
    # Retrieve relevant CIS controls and Terraform documentation
    retrieved_docs = vector_store.similarity_search(prompt, k=3)
    context = "\n\n".join([doc.page_content for doc in retrieved_docs])
    
    rag_prompt = f"{SYSTEM_PROMPT}\n\nContext:\n{context}\n\nQuery: {prompt}"
    return llm.invoke(rag_prompt)
```

**Example Context Retrieved**:
```
CIS Control 2.1.1: Ensure S3 bucket access is not public

Description: S3 buckets should not allow public read or write access
Remediation: Use aws_s3_bucket_public_access_block to block public access
Resource Type: aws_s3_bucket

CIS Control 2.1.2: Ensure S3 bucket encryption is enabled

Description: S3 buckets should have server-side encryption enabled
Remediation: Use aws_s3_bucket_server_side_encryption_configuration
Resource Type: aws_s3_bucket
```

**Example Full RAG Prompt**:
```
[System Prompt]

Context:
CIS Control 2.1.1: Ensure S3 bucket access is not public
    
Description: S3 buckets should not allow public read or write access
Remediation: Use aws_s3_bucket_public_access_block to block public access
Resource Type: aws_s3_bucket

CIS Control 2.1.2: Ensure S3 bucket encryption is enabled
    
Description: S3 buckets should have server-side encryption enabled
Remediation: Use aws_s3_bucket_server_side_encryption_configuration
Resource Type: aws_s3_bucket

Query: Create a secure S3 bucket with versioning and encryption that complies with CIS benchmarks
```

## Feedback Loop Prompts

### Initial Generation
Uses one of the four strategies above.

### Feedback Iteration Prompt
When validation fails, the system automatically generates feedback:

```python
def generate_feedback_prompt(original_prompt, validation_errors):
    feedback_items = []
    for error in validation_errors:
        feedback_items.append(f"- {error}")
    
    feedback_prompt = f"""
{original_prompt}

IMPORTANT: The previous generation had the following issues that MUST be fixed:
{chr(10).join(feedback_items)}

Please generate corrected Terraform code that addresses all these issues.
"""
    return feedback_prompt
```

**Example Feedback Prompt**:
```
Create a secure S3 bucket with versioning and encryption that complies with CIS benchmarks

IMPORTANT: The previous generation had the following issues that MUST be fixed:
- ✗ S3 public access block missing
- ✗ S3 encryption missing
- Syntax error: Invalid argument "acl" for resource "aws_s3_bucket"

Please generate corrected Terraform code that addresses all these issues.
```

## Temperature Settings Used

Based on our research findings:

| Strategy | Optimal Temperature | Performance Characteristics |
|----------|-------------------|----------------------------|
| Zero-Shot | 0.7 | Higher temperature provides more exploration |
| Few-Shot | 0.7 | Benefits from increased creativity |
| Chain-of-Thought | 0.1 | Lower temperature for systematic reasoning |
| RAG | 0.1 | Deterministic outputs with grounded context |

## Model-Specific Adaptations

### Mistral Large Latest
- Works well with all prompting strategies
- Consistent performance across temperature ranges
- Good adherence to system instructions

### Gemini 2.5 Pro
- Excellent performance with RAG strategy
- Benefits from structured prompts
- Strong in security context understanding

## Usage in Research

These prompts were used to evaluate:
- **458 scenarios** from IaC-Eval benchmark
- **4 prompting strategies** × **2 models** × **3 temperatures** = 24 configurations
- **Feedback loops** with up to 4 iterations for convergence
- **CIS compliance validation** using Checkov integration

## Results Summary

| Strategy | Avg Syntax Valid | Avg Compliance | Best Use Case |
|----------|------------------|----------------|---------------|
| Zero-Shot | 44.74% | 31.88% | Simple, standalone resources |
| Few-Shot | 49.44% | 29.68% | Pattern-based generation |
| Chain-of-Thought | 45.67% | 23.08% | Complex reasoning tasks |
| **RAG** | **63.70%** | **40.27%** | **Security-focused, compliant code** |

The RAG strategy with feedback loops achieved **94.12% CIS compliance** in targeted case studies, demonstrating the effectiveness of context-aware prompt engineering.
