# pipelines

One shape for every release pipeline. A repository calls these reusable
workflows at the kit's major version, such as `@v1`, and copies none of
their steps. The kit is a tool beside the Orchard suite, not a member: an
estate may use it, and the suite requires nothing of it.

## How a release runs

The full check runs once, on the machine that lands the change, and the
landing carries a signed proof that it passed (`release-damnit land`). On a
push to `main`:

1. `version.yml` verifies the proof and cuts the version. A commit without
   a valid proof stops here.
2. The build workflows publish what the new tag ships, each signed before
   it is tagged.
3. Beside them, the repository's own check runs again from a clean
   checkout, as a witness. It holds nothing up. It catches a file that was
   never committed, which a working tree hides. A red witness is fixed
   forward.

## The workflows

| Workflow | What it does |
| --- | --- |
| `version.yml` | Verifies the landing proof, cuts the version, and gives the tag to build. Only this job holds the release lock. |
| `image.yml` | Builds one container image for linux/amd64 with its layer cache in the registry, pushes it by digest, signs it, attests a syft SBOM, verifies both, then tags it. |
| `cli.yml` | Builds a Go command line for each platform and publishes it as one signed OCI artifact, and optionally as the release's assets. |
| `plugin.yml` | Zips an agent plugin and publishes it as one signed OCI artifact. |

The actions they share, also callable on their own:

| Action | What it does |
| --- | --- |
| `actions/sign` | Signs any number of digests at once, attests an SBOM to each image, verifies, then tags. |
| `actions/check-tag` | Fails unless the tag matches the repository's version file. |
| `actions/tools` | Puts cosign, syft, and oras on the PATH from their own pinned images. |

## A release that calls the kit

```yaml
name: Release
on:
  push:
    branches: [main]
permissions:
  contents: write
  packages: write
  id-token: write
jobs:
  witness:
    if: ${{ !contains(github.event.head_commit.message, '[skip ci]') }}
    permissions:
      contents: read
    uses: ./.github/workflows/test.yml
  version:
    uses: orchard-suite/pipelines/.github/workflows/version.yml@v1
    with:
      allowed-signers: ${{ vars.RELEASE_DAMNIT_ALLOWED_SIGNERS }}
  image:
    needs: version
    if: needs.version.outputs.tag != ''
    uses: orchard-suite/pipelines/.github/workflows/image.yml@v1
    with:
      tag: ${{ needs.version.outputs.tag }}
      image: ghcr.io/acme/app
```

Each workflow's inputs are documented in the file itself.

## Versions

A breaking change to an input or an output is a new major version, and a
caller moves to it on purpose. Every release moves its major tag to itself.

## License

MIT.
