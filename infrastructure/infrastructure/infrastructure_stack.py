from pathlib import Path

from constructs import Construct

from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
    aws_s3 as s3,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_s3_deployment as s3_deployment,
)


class CloudResumeStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:

        super().__init__(scope, construct_id, **kwargs)

        # 1. Create a private S3 bucket
        website_bucket = s3.Bucket(
            self,
            "ResumeWebsiteBucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        # 2. Create CloudFront distribution
        distribution = cloudfront.Distribution(
            self,
            "ResumeDistribution",
            default_root_object="index.html",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3BucketOrigin.with_origin_access_control(
                    website_bucket
                ),
                viewer_protocol_policy=(
                    cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS
                ),
                cache_policy=cloudfront.CachePolicy.CACHING_OPTIMIZED,
                compress=True,
            ),
        )

        # 3. Locate the frontend folder
        project_root = Path(__file__).resolve().parents[2]
        frontend_path = project_root / "frontend"

        if not frontend_path.exists():
            raise FileNotFoundError(f"Frontend folder not found: {frontend_path}")

        # 4. Upload frontend files to S3
        s3_deployment.BucketDeployment(
            self,
            "DeployResumeWebsite",
            sources=[s3_deployment.Source.asset(str(frontend_path))],
            destination_bucket=website_bucket,
            distribution=distribution,
            distribution_paths=["/*"],
        )

        # 5. Output website URL
        CfnOutput(
            self,
            "ResumeWebsiteURL",
            value=f"https://{distribution.distribution_domain_name}",
        )

        CfnOutput(self, "WebsiteBucketName", value=website_bucket.bucket_name)

        CfnOutput(self, "CloudFrontDistributionID", value=distribution.distribution_id)
