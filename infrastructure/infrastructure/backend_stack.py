from pathlib import Path

from constructs import Construct
from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
    Duration,
    aws_dynamodb as dynamodb,
    aws_lambda as lambda_,
    aws_apigateway as apigateway,
)

from aws_cdk import aws_logs as logs


class ResumeBackendStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        # 1. DynamoDB table
        visitor_table = dynamodb.Table(
            self,
            "VisitorCounterTable",
            table_name="ResumeVisitorCounter",
            partition_key=dynamodb.Attribute(
                name="id", type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            point_in_time_recovery=True,
            removal_policy=RemovalPolicy.DESTROY,
        )

        lambda_log_group = logs.LogGroup(
            self,
            "VisitorCounterLogGroup",
            log_group_name=f"/aws/lambda/ResumeVisitorCounterFunction",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=RemovalPolicy.DESTROY,
        )

        # 2. Locate the Lambda source code
        project_root = Path(__file__).resolve().parents[2]
        lambda_path = project_root / "backend" / "visitor_counter"

        if not lambda_path.exists():
            raise FileNotFoundError(f"Lambda folder not found: {lambda_path}")

        # 3. Create Lambda function
        counter_function = lambda_.Function(
            self,
            "VisitorCounterFunction",
            function_name="ResumeVisitorCounterFunction",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="handler.lambda_handler",
            code=lambda_.Code.from_asset(str(lambda_path)),
            timeout=Duration.seconds(10),
            environment={"TABLE_NAME": visitor_table.table_name},
            log_group=lambda_log_group,
        )

        # 4. Grant Lambda permission to access DynamoDB
        visitor_table.grant_read_write_data(counter_function)

        # 5. Create API Gateway
        api = apigateway.RestApi(
            self,
            "VisitorCounterAPI",
            rest_api_name="Resume Visitor Counter API",
            description="API for the Cloud Resume Challenge visitor counter",
            deploy_options=apigateway.StageOptions(
                throttling_rate_limit=5, throttling_burst_limit=10
            ),
            default_cors_preflight_options=apigateway.CorsOptions(
                allow_origins=["*"],
                allow_methods=["GET"],
                allow_headers=["Content-Type"],
            ),
        )

        # 6. Create /count endpoint
        count_resource = api.root.add_resource("count")

        lambda_integration = apigateway.LambdaIntegration(counter_function)

        count_resource.add_method("GET", lambda_integration)

        # 7. Output API URL
        CfnOutput(self, "VisitorCounterAPIURL", value=f"{api.url}count")

        CfnOutput(self, "VisitorCounterTableName", value=visitor_table.table_name)
