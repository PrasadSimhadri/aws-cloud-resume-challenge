#!/usr/bin/env python3

import aws_cdk as cdk

from infrastructure.infrastructure_stack import CloudResumeStack
from infrastructure.backend_stack import ResumeBackendStack

app = cdk.App()

# Original frontend infrastructure
CloudResumeStack(app, "CloudResumeStack")

# New backend infrastructure
ResumeBackendStack(app, "CloudResumeBackendStack")

app.synth()
