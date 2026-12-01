mock_provider "aws" {}

run "private_sandbox" {
  command = plan
  variables {
    name            = "example-sandbox"
    vpc_cidr        = "10.40.0.0/16"
    private_subnets = { "us-east-1a" = "10.40.0.0/24", "us-east-1b" = "10.40.1.0/24" }
    tags            = { Owner = "platform", Environment = "sandbox", CostCenter = "engineering" }
  }
  assert {
    condition     = output.public_block_enabled && output.versioning_enabled
    error_message = "Storage must block public access and enable versioning."
  }
}
