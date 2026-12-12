plugin "terraform" {
    enabled = true
    preset = "all"
}

plugin "google" {
    enabled = true
    version = "0.41.0"
    source  = "github.com/terraform-linters/tflint-ruleset-google"
}

rule "terraform_standard_module_structure" {
    enabled = false
}
