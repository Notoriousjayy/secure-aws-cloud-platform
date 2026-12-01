mock_provider "aws" {}

run "reject_single_subnet" {
  command = plan
  variables {
    name            = "example-sandbox"
    vpc_cidr        = "10.40.0.0/16"
    private_subnets = { "us-east-1a" = "10.40.0.0/24" }
  }
  expect_failures = [var.private_subnets]
}
