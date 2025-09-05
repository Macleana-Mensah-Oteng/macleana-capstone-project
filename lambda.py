import boto3
import json
import os

# ==============================
# Macleana's Capstone Project
# AWS Lambda: Automated Translation Pipeline
# ==============================

# AWS clients
s3 = boto3.client("s3")
translate = boto3.client("translate")

# Environment variable for response bucket
RESPONSE_BUCKET = os.environ["RESPONSE_BUCKET"]

def lambda_handler(event, context):
    """
    Lambda function triggered by S3 (request bucket).
    Reads a JSON file, translates text using AWS Translate,
    and stores the output JSON in the response bucket.
    """

    for record in event["Records"]:
        request_bucket = record["s3"]["bucket"]["name"]
        request_key = record["s3"]["object"]["key"]

        try:
            # Step 1: Download the request file
            obj = s3.get_object(Bucket=request_bucket, Key=request_key)
            request_data = json.loads(obj["Body"].read())

            # Step 2: Extract translation parameters
            source_lang = request_data.get("SourceLanguageCode", "auto")
            target_lang = request_data.get("TargetLanguageCode", "de")  # Default: German
            text_list = request_data.get("TextList", [])

            # Step 3: Translate each text block
            translated_list = []
            for text in text_list:
                result = translate.translate_text(
                    Text=text,
                    SourceLanguageCode=source_lang,
                    TargetLanguageCode=target_lang
                )
                translated_list.append(result["TranslatedText"])

            # Step 4: Build output JSON
            output_data = {
                "Project": "Macleana's Capstone Project",
                "SourceLanguageCode": source_lang,
                "TargetLanguageCode": target_lang,
                "OriginalText": text_list,
                "TranslatedText": translated_list
            }

            # Step 5: Define response object path
            output_key = request_key.replace("requests/", "translations/")

            # Step 6: Save result to response bucket
            s3.put_object(
                Bucket=RESPONSE_BUCKET,
                Key=output_key,
                Body=json.dumps(output_data, ensure_ascii=False, indent=2).encode("utf-8")
            )

            print(f"✅ Translation complete! File saved to s3://{RESPONSE_BUCKET}/{output_key}")

        except Exception as e:
            print(f"❌ Error processing file {request_key} from {request_bucket}: {str(e)}")
            raise e
