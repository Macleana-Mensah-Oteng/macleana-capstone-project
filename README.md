
# Macleana's Capstone Project

This project is a serverless Infrastructure-as-Code (IaC) solution that automatically translates text stored in JSON files using AWS services and Terraform.

## Objectives

- Design and deploy an IaC-based serverless system for translation.
- Automate upload → translate → output workflow.
- Ensure scalability and low-cost operation (within AWS Free Tier).

## Architecture

- **AWS Translate**: Provides real-time language translation.
- **Amazon S3**: Stores input requests and output translations.
- **AWS Lambda**: Processes requests triggered by S3 events.
- **Terraform**: Provisions all infrastructure automatically.
- **Boto3 (Python)**: Powers the Lambda translation logic.

+-------------+       +-----------------+       +---------------+
| Request S3  | --->  |  Lambda (Boto3) | --->  | Response S3   |
| (Input JSON)|       | + AWS Translate |       | (Translated   |
|             |       |                 |       |   JSON files) |
+-------------+       +-----------------+       +---------------+

## Workflow

1. **Upload** a JSON file (see `request.json` example) to the S3 request bucket.
2. **S3 Event** triggers the Lambda function.
3. **Lambda** reads the file, translates the text using AWS Translate, and writes the result to the S3 response bucket.
4. **Lifecycle policies** automatically clean up old files.

## Example Input (`request.json`)

```json
{
	"Project": "Macleana's Capstone Project",
	"SourceLanguageCode": "en",
	"TargetLanguageCode": "fr",
	"TextList": [
		"Hello, this is Macleana's Capstone Project!"
	]
}
```

## Example Output (Translated JSON)

```json
{
	"Project": "Macleana's Capstone Project",
	"SourceLanguageCode": "en",
	"TargetLanguageCode": "fr",
	"OriginalText": [
		"Hello, this is Macleana's Capstone Project!"
	],
	"TranslatedText": [
		"Bonjour, c'est le projet Capstone de Macleana !"
	]
}
```

## Deployment

1. **Configure AWS credentials** for Terraform.
2. Run `terraform init` to initialize.
3. Run `terraform apply` to provision resources.
4. Zip `lambda.py` as `lambda.zip` and ensure it is in the project root.
5. Upload a JSON file to the request S3 bucket to trigger translation.
6. Check the response S3 bucket for the translated output.
7. Run `terraform destroy` to destroy resources that was created.

## AWS Resources Created

The following AWS resources are provisioned by Terraform:

- **S3 Buckets**
	- `macleana-capstone-requests` (input/request bucket)
	- `macleana-capstone-responses` (output/response bucket)
- **S3 Bucket Lifecycle Policies**
	- `aws_s3_bucket_lifecycle_configuration.request_lifecycle` (expire requests after 7 days)
	- `aws_s3_bucket_lifecycle_configuration.response_lifecycle` (expire responses after 30 days)
- **IAM Role**
	- `macleana-capstone-lambda-role` (for Lambda execution)
- **IAM Policy**
	- `macleana-capstone-lambda-policy` (permissions for Translate, S3, and CloudWatch Logs)
- **Lambda Function**
	- `macleana-capstone-lambda` (translation logic)
- **S3 Bucket Notification**
	- `aws_s3_bucket_notification.request_trigger` (triggers Lambda on new JSON uploads)
- **Lambda Permission**
	- `aws_lambda_permission.allow_s3` (allows S3 to invoke Lambda)

## Files

- `main.tf`: Terraform configuration for AWS resources.
- `lambda.py`: Lambda function code for translation.
- `lambda.zip`: Zipped Lambda deployment package.
- `request.json`: Example input file.
- `terraform.tfstate*`: Terraform state files.