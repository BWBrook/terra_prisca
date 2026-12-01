# Upstream inputs

Files copied unmodified from later implementations of a model, under their
licences.

| File | Source | Size | Git blob | SHA-256 |
|---|---|---|---|---|
| `copse_forcings.mat` | [PALEOcopse.jl](https://github.com/PALEOtoolkit/PALEOcopse.jl) at `4d9b7a61f7ca003cb059bc2b438e77f33602ced9`, `src/Forcings/copse_forcings.mat`. S. J. Daines's MATLAB COPSE at `7cd08f4e0b9262d701f5189a42110eab76325cf9` carries the same blob. | 5,878 bytes | `8f3450ab7602b0334321e6df630decabd34bf56f` | `7756eaba233e52c0d7f948249e4fc22d4c402e441fc690edac23b4dee4ad16b3` |

`copse_forcings.mat` holds one variable, `copse_forcings`. It has 552 rows of
age (years before present), uplift U, degassing D, plant weathering
enhancement W and plant evolution E, from 600 Ma to the present. Its MATLAB
header dates this copy to 21 November 2013. Daines describes it as data from
Bergman's COPSE run, modified to remove missing entries.

The forcing history is that of Bergman, Lenton & Watson (2004), *Am. J. Sci.*
304, 397–437,
[doi:10.2475/ajs.304.5.397](https://doi.org/10.2475/ajs.304.5.397).
PALEOcopse.jl distributes the file under the MIT licence. Its copyright and
permission notice is in [`LICENSE-PALEOcopse.jl`](LICENSE-PALEOcopse.jl), as
read at the same revision.

The COPSE reconstruction reads it as reading R11(c), its default since CP-R86
(board thread 201). `copse2004.forcing_table()` checks the git blob before use.
See the model page, [`../README.md`](../README.md).
