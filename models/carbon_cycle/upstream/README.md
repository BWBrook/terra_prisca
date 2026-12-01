# Upstream inputs

Files copied unmodified from later implementations of a model, under their
licences.

| File | Source | Size | Git blob | SHA-256 |
|---|---|---|---|---|
| `copse_forcings.mat` | [PALEOcopse.jl](https://github.com/PALEOtoolkit/PALEOcopse.jl) at `4d9b7a61f7ca003cb059bc2b438e77f33602ced9`, `src/Forcings/copse_forcings.mat`. S. J. Daines's MATLAB COPSE at `7cd08f4e0b9262d701f5189a42110eab76325cf9` carries the same blob. | 5,878 bytes | `8f3450ab7602b0334321e6df630decabd34bf56f` | `7756eaba233e52c0d7f948249e4fc22d4c402e441fc690edac23b4dee4ad16b3` |
| `base_514_namechange.txt` | PALEOcopse.jl at the same revision, `examples/COPSE/COPSE_test_output/base_514_namechange.txt`. Daines's MATLAB COPSE carries the same file with LF line endings (114,981 bytes, blob `5c7340dc12de84e73f4a044061343d0199afa43c`). | 115,583 bytes | `4023b64186ab0ba87832d5b94d06c46167c54c0e` | `1f5bd7dfd4cd3968dd30e2264e9cc7cd6859b0aea53883e78397d56ec9b62da4` |

Both files come from the work of Bergman, Lenton & Watson (2004), *Am. J.
Sci.* 304, 397–437,
[doi:10.2475/ajs.304.5.397](https://doi.org/10.2475/ajs.304.5.397).
PALEOcopse.jl distributes them under the MIT licence. Its copyright and
permission notice is in [`LICENSE-PALEOcopse.jl`](LICENSE-PALEOcopse.jl), as
read at the same revision.

## The forcing table

`copse_forcings.mat` holds one variable, `copse_forcings`. It has 552 rows of
age (years before present), uplift U, degassing D, plant weathering
enhancement W and plant evolution E, from 600 Ma to the present. Its MATLAB
header dates this copy to 21 November 2013. Daines describes it as data from
Bergman's COPSE run, modified to remove missing entries.

The COPSE reconstruction reads it as reading R11(c), its default since CP-R86
(board thread 201). `copse2004.forcing_table()` checks the git blob before use.

## The archived baseline output

`base_514_namechange.txt` is the output of Bergman's baseline COPSE run, which
both later implementations ship as their "Bergman (2004)" comparison.
PALEOcopse.jl's loader (`examples/COPSE/compare_output.jl`) describes it as
"Noam's COPSE run (header changed to remove brackets)". It has 601 rows, from
600 to 0 Ma in steps of 1 Myr, each giving the age and 28 outputs. It is
consistent with the published run 1 at drawing precision (Tier 2 on the model
page). The executable that wrote it is unidentified.

The file has CRLF line endings. The repository's `.gitattributes` marks it
`-text`, so Git stores and checks it out byte for byte under any line-ending
setting (CP-R104). `copse2004_archive.read()` checks its SHA-256.

See the model page, [`../README.md`](../README.md).
