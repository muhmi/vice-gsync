# macOS package directory from a slash-containing Git ref

The macOS CI job compiled successfully, then failed creating its distribution
directory. `make-bindist_osx.sh` appended GITHUB_REF_NAME directly to the name;
`feature/live-video-preferences` introduced a path separator whose parent did
not exist. Main-branch packaging had not exercised that case.

Running the unchanged directory-creation prefix with only the ref changed
passed for main and a hyphenated branch, and reproduced the failure for the
slash branch. The packaging regression also failed for a nested release ref.
Restricting the ref suffix to ASCII letters, digits, dot, underscore and
hyphen, replacing other characters with hyphens, kept it a single safe path
component. The regression also verified punctuation replacement and unchanged
safe names. This isolated check did not verify DMG creation.

Ref: [failed CI job](https://github.com/muhmi/vice-gsync/actions/runs/46585754975/job/142431133809),
`PackagingTests.test_macos_distribution_flattens_github_ref_names` in
[test_packaging.py](../../vice/build/github-actions/test_packaging.py).
