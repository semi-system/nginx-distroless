# Contributing to nginx-distroless

Bug reports, fixes and ideas are welcome, in Vietnamese or English. Please read the
[code of conduct](https://github.com/semi-system/.github/blob/main/CODE_OF_CONDUCT.md) first. Security problems do **not** go into an issue: see [SECURITY.md](SECURITY.md).

## Reporting a bug

Use the [issue form](https://github.com/semi-system/nginx-distroless/issues/new/choose). The exact image tag or digest and a way to reproduce the problem
help most. Everybody can read an issue: remove passwords, keys, addresses and hostnames first.

## Building and testing

```sh
docker build -t nginx-distroless .
docker run --rm -p 8080:8080 --read-only --tmpfs /tmp nginx-distroless
docker run --rm -p 8080:8080 --read-only --tmpfs /tmp -e IS_MS_ON=true nginx-distroless
```

Try both runs: without and with the WAF.

## What is easy to miss

- **`nginx.conf` and `nginx-ms.conf` go together.** A change to one usually belongs in the other, or in `common.conf`.
- **Sources resolve to the newest stable tag at build time.** Pin one with `--build-arg` to reproduce a problem.
- **There is no shell in the image.** The entrypoint is the static program in `entrypoint.c`.
- **Version bumps are automatic.** Renovate updates the pinned versions every week, so a pull request
  for one is only needed when it takes a code change as well.

## Pull requests

1. One focused change, from a branch of `main`.
2. Commit messages follow Conventional Commits (`fix:`, `feat:`, `ci:`, `docs:`).
3. The checks of the pull request pass. They build and scan, and publish nothing.
4. The description says what changes for whoever uses nginx-distroless, and how it was tested.

What you contribute is under the [Apache License 2.0](LICENSE), like the rest.
