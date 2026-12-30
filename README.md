# pipelines

One shape for every release pipeline. A repository calls this reusable
workflow and actions at the kit's major version, such as `@v2`, and
copies none of their steps. The kit is a tool beside the Orchard suite, not a member: an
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
   checkout, as a witness: its own workflow, started by the same push, so
   the release run ends when the release publishes. It holds nothing up. It catches a file that was
   never committed, which a working tree hides. A red witness is fixed
   forward.
4. Last, `released.yml` checks that everything the release published
   exists and carries the repository's signature, then moves the branch
   `released` to the release's commit, fast-forward only. An estate's
   deploy tool follows that branch and deploys the version its version
   file names.

## What is in it

`version.yml` is a reusable workflow. It verifies the landing proof, cuts
the version, and gives the tag to build. Only its job holds the release
lock, so a release waits for the one before it to tag, never for it to
build.

`released.yml` is a reusable workflow too. Given the release's tag and
every artifact it publishes, it verifies each signature and moves the
branch `released` forward to that tag's commit.

Everything that publishes is a composite action, run as a step of the
caller's own job. That keeps the caller's workflow as the signer: a keyless
signature names the workflow it was made in, and whoever verifies a release
checks for the repository that built it, not for this kit.

| Action | What it does |
| --- | --- |
| `actions/image` | Builds one container image for linux/amd64 with its layer cache in the registry, pushes it by digest, signs it, attests a syft SBOM, verifies both, then tags it. |
| `actions/cli` | Builds a Go command line for each platform and publishes it as one signed OCI artifact, and optionally as the release's assets. Its `dist` output is the folder of built files, for a later step of the same job that ships the same programs. |
| `actions/plugin` | Zips an agent plugin and publishes it as one signed OCI artifact; an optional `build` command first makes a file the zip carries that the repository does not hold, and the zip can also go on the GitHub release. |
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
  version:
    uses: orchard-suite/pipelines/.github/workflows/version.yml@v2
    with:
      allowed-signers: ${{ vars.RELEASE_DAMNIT_ALLOWED_SIGNERS }}
  image:
    needs: version
    if: needs.version.outputs.tag != ''
    runs-on: ubuntu-latest
    steps:
      - uses: orchard-suite/pipelines/actions/image@v2
        with:
          tag: ${{ needs.version.outputs.tag }}
          image: ghcr.io/acme/app
  released:
    needs: [version, image]
    uses: ./.github/workflows/released.yml
    with:
      ref: ${{ needs.version.outputs.tag }}
```

The repository's own `released.yml` names what its release publishes, and
also runs by hand to move the branch to a later release:

```yaml
name: Released
on:
  workflow_call:
    inputs:
      ref: { type: string, required: true }
  workflow_dispatch:
    inputs:
      ref: { type: string, required: true }
permissions:
  contents: write
  packages: read
jobs:
  move:
    uses: orchard-suite/pipelines/.github/workflows/released.yml@v2
    with:
      ref: ${{ inputs.ref }}
      artifacts: |
        ghcr.io/acme/app:{version}
```

The witness is the repository's own test workflow, started by the same
push:

```yaml
name: Test
on:
  pull_request:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: make check
```

Each workflow's and action's inputs are documented in the file itself.

## Versions

A breaking change to an input or an output is a new major version, and a
caller moves to it on purpose. Every release moves its major tag to itself.

## License

MIT.
