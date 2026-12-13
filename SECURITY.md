# Security policy

## Supported versions

Security fixes are applied to the latest `0.1.x` release and the current `main`
branch.

## Reporting a vulnerability

Report vulnerabilities privately through GitHub Security Advisories:

https://github.com/tudor-22/PrismMLX/security/advisories/new

Do not open a public issue, discussion or pull request for a suspected
vulnerability. Include:

- the affected version or commit;
- macOS and Apple silicon details;
- the model repository and revision when relevant;
- reproduction steps or a minimal proof of concept;
- the expected and observed impact;
- any suggested mitigation.

Please avoid attaching private model weights, access tokens or personal data.
Maintainers will acknowledge the report through the private advisory and
coordinate disclosure after a fix is available.

## Security scope

Relevant areas include:

- authentication for non-loopback API binding;
- model-directory and Hugging Face snapshot resolution;
- custom model code and file loading;
- request-size, context-length and concurrency limits;
- path traversal and unsafe checkpoint metadata;
- denial of service through malformed prompts or model configuration;
- credential or sensitive-data exposure in logs.
