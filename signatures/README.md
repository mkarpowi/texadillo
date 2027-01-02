# Verify a Texadillo download

The `.sig` files here are detached OpenSSH signatures for the Ubuntu packages. Use the signature with exactly the same filename as your download, plus `.sig`.

1. Download [allowed_signers](https://raw.githubusercontent.com/mkarpowi/texadillo/main/signatures/allowed_signers) and the signature for your version: [0.14.3](https://raw.githubusercontent.com/mkarpowi/texadillo/main/signatures/texadillo_0.14.3_all.deb.sig), [0.14.2](https://raw.githubusercontent.com/mkarpowi/texadillo/main/signatures/texadillo_0.14.2_all.deb.sig), [0.14.1](https://raw.githubusercontent.com/mkarpowi/texadillo/main/signatures/texadillo_0.14.1_all.deb.sig) or [0.14.0](https://raw.githubusercontent.com/mkarpowi/texadillo/main/signatures/texadillo_0.14.0_all.deb.sig). Save them beside the package.
2. Confirm the signing key fingerprint against a trusted copy of [the maintainer’s public keys](https://github.com/mkarpowi.keys). The expected Ed25519 fingerprint is `SHA256:/mYHRjdZS7U7uR5qiZH6q/ZFW/9xOdlQp608j/clRFM`.
3. Run this in the download folder, changing the filename to the version you downloaded.

```sh
package=texadillo_0.14.3_all.deb
ssh-keygen -Y verify -f allowed_signers -I mkarpowi -n file \
  -s "$package.sig" < "$package"
```

Look for `Good "file" signature for mkarpowi` and the matching fingerprint. If verification fails or the fingerprint differs, stop before installing.

The signature covers the exact bytes of the package. The 0.14.0 signature was added after release. That version has a known Talk privacy issue. Update to 0.14.1 or later before using Talk.
