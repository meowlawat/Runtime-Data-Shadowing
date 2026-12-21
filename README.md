# Runtime Data Shadowing (RDS) via Intel SGX

Code and evaluation materials for **Runtime Data Shadowing: A Trusted Execution Environment (TEE) Approach for Secure Medical Data Sharing** (CICPS 2027, revised submission).

RDS investigates field-level, role-dependent projection of individual medical records inside an Intel SGX enclave. The prototype implements the projection logic for two example roles. Its aim is to study the cost of this primitive and its suitability as a component of a secure data-sharing architecture.

## Architecture and security scope

![RDS system architecture](architecture.png)

The figure shows the intended deployment architecture. Production operation requires an attested, non-debug enclave, encrypted and authenticated input and output, verified identity-to-role binding, secure key management, and replay protection. These deployment components have not been implemented or benchmarked end to end in this prototype.

In the benchmark implementation, the untrusted host generates test records in ordinary RAM, selects a record and role, invokes the enclave, and receives the projected view in plaintext. The enclave is requested in debug mode. SGX isolates enclave-local processing under its platform assumptions, but the host already sees both plaintext endpoints and can supply the role. The prototype therefore does not establish confidentiality against a compromised host.

![Record projection paths](reproducibility/workflow.png)

Controlled-channel, cache, timing, and transient-execution attacks (including Foreshadow and Spectre) are outside the measured security scope. A production deployment requires applicable firmware and microcode updates, current attestation collateral, speculative-execution hardening and data-oblivious access patterns. These mitigations have not been evaluated here. No negligible-leakage, constant-time, regulatory-compliance or anonymity guarantee is claimed.

## Evaluation

### SGX projection benchmark

- Reported system: Intel Core i5-8500, 8 GB DDR4 RAM, Ubuntu 20.04 LTS, kernel 5.4.0-150-generic, Intel SGX Linux SDK v2.17 and GCC 9.4.0.
- Reported SGX reserved region: 128 MB (the process RSS reported by the benchmark is not EPC usage).
- Each run generates one million fixed-size records in host memory and attempts one million serial random-access projection calls using the full-view role.
- Workload design was based on the 100-patient MIMIC demonstration cohort, as described in the revised paper. The published benchmark driver generates test records locally and does not retain a mapping from the generated records to source patient rows.
- The measured interval includes random-index generation, the enclave call and associated copying, and output formatting. Initialization, record generation, authentication, application-level encryption and attestation are excluded.
- Individual ECALL return statuses and call timestamps were not logged. The results summarize attempted operations and run-level mean latency.

The following statistics are derived from the 100 run summaries in [benchmark_log.txt](benchmark_log.txt). The original log is preserved.

| Metric | Mean | Sample SD | Median | P99 across runs | 95% CI for mean |
|---|---:|---:|---:|---:|---:|
| Latency (µs/attempt) | 8.926 | 0.083 | 8.914 | 9.215 | 8.910–8.942 |
| Throughput (attempts/s) | 112,047 | 1,038 | 112,182 | 113,718 | 111,839–112,245 |

The percentile bootstrap uses 100,000 paired run resamples, seed 20261218. These percentiles characterize run means and do not establish per-request tail latency or real-time determinism. The initial 3.06 µs native reference suggested a 2.9× difference, but matched native logs are not included; it is not a controlled estimate of SGX overhead. Separate phase timing, thread saturation and paging claims are not supported by the published logs.

### Clinical-data-derived projection workload

The supplementary workload maps the public [MIMIC-IV Clinical Database Demo v2.2](https://physionet.org/content/mimic-iv-demo/2.2/) to the prototype's record schema. It uses 4,506 diagnosis rows from 100 patients and 275 encounters, with 1,474 distinct ICD version/code pairs. Subject identifiers are locally remapped, identity fields are artificial markers, and diagnosis descriptions are bounded to 63 UTF-8 bytes.

The two supported roles and one unrecognized role are checked for every record, both directly and through a native software-copy wrapper. All 27,036 functional checks pass. These native checks evaluate the output policy and artificial identifier masking; they do not test SGX isolation or ensure anonymity.

In 15 paired trials of 200,000 calls per path on a separate AMD EPYC 9V45 Linux environment (GCC 14.2.0, `-O2 -std=c++14`):

| Execution path | Median trial mean |
|---|---:|
| Direct native projection | 62.79 ns/op |
| Native projection with software copy wrapper | 92.08 ns/op |

Median paired ratio: 1.45×. This is software-path overhead, with the same records, role order and input sequence. It is not an ECALL measurement or a comparison of AMD and Intel processors.

RDS evaluates a bounded record projection. Secure SQL systems and analytics platforms include different operations (query planning, indexing, joining or aggregation), so their end-to-end latencies are not directly comparable.

### Structural disclosure

For the six populated logical fields, the researcher policy returns age and diagnosis, excluding four of six fields (66.7%). The original program's `Security Cover` output (64.58%) is a size-based estimate computed from 192 input bytes and 68 assumed allowed bytes. It is not a measurement of network-byte savings, re-identification risk or confidentiality. The tested fixed output structure is 272 bytes.

## Repository layout

- `App/`: untrusted host and benchmark driver.
- `Enclave/`: enclave projection function, EDL interface and configuration.
- `Makefile`: original SGX build configuration.
- `benchmark_log.txt`: original 100-run benchmark summaries.
- `reproducibility/`: analysis scripts, aggregate results, native workload mapping, functional tests and figure-generation scripts.
- `architecture.png`, `execution_flow.png`: original design illustrations retained for provenance. The execution-flow illustration includes timing annotations from the earlier report; the updated schematic is shown above.

The original benchmark source is retained at commit [2304c601](https://github.com/meowlawat/Runtime-Data-Shadowing/tree/2304c60136911c192ac5063eea3d7a40c8096fc7).

## Build and run

### SGX hardware prototype

The original build requires a supported SGX-capable CPU, SGX enabled in firmware, the Intel SGX Linux SDK and compatible driver/runtime, and a developer-generated enclave signing key named `enclave_private_test.pem`. Use a test key only; never commit private keys.

```bash
source /opt/intel/sgxsdk/environment
openssl genrsa -3 -out enclave_private_test.pem 3072
make
./app
```

The Makefile defaults to hardware mode. Hardware results depend on platform configuration, thermal state and scheduling.

### Reproduce analysis and native tests

See [reproducibility/README.md](reproducibility/README.md) for commands and dependencies. Reproducing the published SGX summary statistics requires only Python 3. The native clinical-data tests require a C++14 compiler and the public MIMIC-IV demo tables. No SGX device is required for the native tests.

Patient-level data and generated workload records are not distributed in this repository. The public dataset can be acquired directly from PhysioNet under its stated access and licensing terms.
