from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
    aws_s3 as s3,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_lambda as lambda_,
    aws_apigateway as apigateway,
    aws_dynamodb as dynamodb,
)
from constructs import Construct

class SimpleFormInfrastructureStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, env_name: str = "staging", **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # DynamoDB Table
        table = dynamodb.Table(
            self, f"SimpleForm-{env_name}-Table",
            partition_key=dynamodb.Attribute(name="id", type=dynamodb.AttributeType.STRING),
            removal_policy=RemovalPolicy.DESTROY  # For dev/staging only
        )

        # Lambda Function (source from backend repo)
        # Note: The code for this lambda is expected to be in ../simple-form-backend/src
        backend_lambda = lambda_.Function(
            self, f"SimpleForm-{env_name}-Lambda",
            runtime=lambda_.Runtime.PYTHON_3_9,
            handler="index.handler",
            code=lambda_.Code.from_asset("../simple-form-backend/src"),
            environment={
                "TABLE_NAME": table.table_name,
                "ENVIRONMENT": env_name
            },
        )
        table.grant_read_write_data(backend_lambda)

        # API Gateway (basic REST proxy)
        api = apigateway.RestApi(self, f"SimpleForm-{env_name}-API", rest_api_name=f"simple-form-{env_name}-api")
        integration = apigateway.LambdaIntegration(backend_lambda, proxy=True)
        api.root.add_method("POST", integration)

        # S3 bucket for frontend (public website hosting)
        website_bucket = s3.Bucket(
            self, f"SimpleForm-{env_name}-frontend-bucket",
            website_index_document="index.html",
            website_error_document="index.html",
            public_read_access=True,
            block_public_access=s3.BlockPublicAccess(
                block_public_acls=False,
                block_public_policy=False,
                ignore_public_acls=False,
                restrict_public_buckets=False
            ),
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        # CloudFront distribution with S3 website origin
        distribution = cloudfront.Distribution(
            self, f"SimpleForm-{env_name}-distribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.HttpOrigin(f"{website_bucket.bucket_name}.s3-website-us-west-2.amazonaws.com"),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS
            ),
            default_root_object="index.html"
        )

        # CloudFormation outputs
        CfnOutput(self, "ApiUrl", value=api.url)
        CfnOutput(self, "BucketName", value=website_bucket.bucket_name)
        CfnOutput(self, "DistributionId", value=distribution.distribution_id)
        CfnOutput(self, "CloudFrontDomain", value=distribution.domain_name)