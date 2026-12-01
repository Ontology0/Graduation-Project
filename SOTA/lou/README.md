# Lou et al. (arXiv 2610.20067) 재현: NQ-Swap · Llama-3.1-8B-Instruct

> **상태:** 2026-11-26 Colab에서 1회 실행했습니다. Unsteered와 Acc_ctx는 재현되었고, Acc_par는 부분 재현입니다(α⁺=1.6에서 논문보다 −9.2%p). 자세한 내용은 [결과](#결과)에 있습니다.
>
> **팀 평가 체계 실행(2026-11-30 추가, 미실행):** Lou steering을 PACER·CK-PLUG·ContextFocus와 같은 표(세트별 4-state strict EM)에 넣기 위한 파이프라인은 [팀 평가 체계 파이프라인](#팀-평가-체계-파이프라인-team_eval)에 있습니다. 아래 Table 1 재현과는 입력·프롬프트·채점이 모두 다릅니다.

목표는 논문 Table 1의 NQ-Swap Llama 열입니다.

| 설정 | Acc_par | Acc_ctx |
|---|---:|---:|
| Unsteered | 33.7 | 49.4 |
| Ours (layer 10, resid-post) | 56.8 | 55.5 |

`upstream/`은 원 저자 저장소([AheadOFpotato/knowledge_selection_steering](https://github.com/AheadOFpotato/knowledge_selection_steering))의 submodule이며 **수정하지 않습니다**. 이 디렉터리의 스크립트는 upstream 코드를 호출하기만 합니다. 예외는 `scripts/table1.py`의 α⁻ 선택 로직으로, upstream에 해당 기능이 없어 따로 작성했습니다([차이 7](#논문과-upstream-코드의-차이)).

## 파일

| 파일 | 역할 |
|---|---|
| [colab_run.ipynb](colab_run.ipynb) | Colab(L4/A100) 진입점: Drive 연결, `sota/lou` clone(`--recurse-submodules`), 설치, `HF_TOKEN` secret, 경로 설정, 단계별 실행 |
| [scripts/download_model.sh](scripts/download_model.sh) | `meta-llama/Llama-3.1-8B-Instruct` → `$MODEL_ROOT/Meta-Llama-3.1-8B-Instruct`(safetensors·json만, commit SHA를 `.hf_revision`에 기록) |
| [scripts/prepare_nqswap.sh](scripts/prepare_nqswap.sh) | `pminervini/NQ-Swap`(split `dev`, 4,746행) → `$DATA_ROOT/NQ-Swap/dev.jsonl`(행 변형 없음, revision·sha256을 `dev.meta.json`에 기록) |
| [scripts/run_nqswap_llama.sh](scripts/run_nqswap_llama.sh) | dump → 방향 추정 + α⁺ 탐색 + test → α⁻ 탐색 + test → unsteered test → 요약 |
| [scripts/table1.py](scripts/table1.py) | val grid에서 α⁻ 선택, test 결과로 Acc_par/Acc_ctx 계산(모델 실행 없음) |
| [REPORT.md](REPORT.md) | 재현 결과 보고: 판정, 주요 발견, SOTA 비교 방침, 다음 단계 |
| [colab_team_eval.ipynb](colab_team_eval.ipynb) · [team_eval/](team_eval/) | 팀 평가 체계로 Lou steering 실행(dev α 탐색 → 세트별 평가 → 4셀 채점). [사양](#팀-평가-체계-파이프라인-team_eval) |
| [scripts/rescore_paper_metric.py](scripts/rescore_paper_metric.py) | 같은 test 출력을 논문 Appendix C 방식으로 재채점(par-only/ctx-only/both/neither). α는 바꾸지 않음 |

## 실행

Colab에서 `colab_run.ipynb`를 위에서부터 실행합니다. 준비물은 다음과 같습니다.

- Colab Secrets의 `HF_TOKEN`: Llama 3.1 라이선스를 승인받은 계정이어야 하며, 노트북 접근을 허용해야 합니다.
- Drive 여유 공간 약 20 GB: 모델 약 16 GB에 dump가 더해집니다. dump NPZ는 행마다 32 layer × 4096 × fp16 × 2 prompt이며, 압축 전 기준 행당 약 0.5 MB입니다.

Drive 경로는 다음과 같습니다.

```text
/content/drive/MyDrive/sota_lou/
├── models/Meta-Llama-3.1-8B-Instruct/   MODEL_ROOT
├── data/NQ-Swap/dev.jsonl               DATA_ROOT
├── dump/llama3-8b-it/NQ-Swap/dev/       DUMP_ROOT
├── steer_result/{par,ctx_sweep,ctx,base}/llama3-8b-it/NQ-Swap/dev__dir_dev__test_dev/
│   └── table1_summary.json              STEER_OUT_ROOT
└── logs/
```

로컬 GPU 서버에서는 네 경로 변수와 `HF_TOKEN`을 export한 뒤 세 스크립트를 순서대로 실행하면 됩니다. upstream 셸 스크립트가 `${var,,}`를 쓰므로 bash 4 이상이 필요합니다.

## upstream에서 확인한 내용

모든 경로는 `upstream/` 기준입니다.

### 경로와 모델 키

- [src/project_paths.py](upstream/src/project_paths.py)는 `DATA_ROOT`, `DUMP_ROOT`, `MODEL_ROOT`, `STEER_OUT_ROOT`를 환경 변수로 받습니다. 기본값은 `data/`, `output/dump`, `models/`, `output/steer_result`입니다. [run/common.sh](upstream/run/common.sh)도 같은 변수를 존중합니다.
- `resolve_model_path`는 `llama3-8b-it`와 `llama3.1-8b-it`를 **둘 다** `$MODEL_ROOT/Meta-Llama-3.1-8B-Instruct`로 매핑합니다. 등록되지 않은 키는 HF hub id로 그대로 넘깁니다.
- **함정:** [run/run_dump_all_datasets.sh](upstream/run/run_dump_all_datasets.sh)는 `MODEL`이 아니라 `MODELS`를 읽고, 기본값은 `llama3-8b-it`입니다. 따라서 upstream README 예시처럼 `MODEL=llama3.1-8b-it`로 dump하면 `dump/llama3-8b-it/`에 저장됩니다. 반면 steering은 `MODEL=llama3.1-8b-it`이면 `dump/llama3.1-8b-it/`을 찾기 때문에 파일을 찾지 못합니다. 이 스크립트는 두 단계 모두 `MODEL_KEY=llama3-8b-it`를 씁니다. 그림 스크립트의 기본 키도 이 값입니다.

### 데이터

- NQ-Swap 입력은 `$DATA_ROOT/NQ-Swap/dev.jsonl` 하나로 고정되어 있습니다. dump 스크립트는 다른 파일명을 거부하고, category도 항상 `dev`로 둡니다.
- 행 형식은 `question`, `org_context`, `org_answer`(list), `sub_context`, `sub_answer`(list)입니다. upstream은 `org_context`와 `sub_context` 키가 있으면 `nq_swap`으로 인식합니다. `pminervini/NQ-Swap`의 열이 정확히 이 다섯 개라서 그대로 저장합니다. `<P>` 태그도 남깁니다.

### 1단계 dump: [src/dump_activations_from_testjsonl.py](upstream/src/dump_activations_from_testjsonl.py)

- 프롬프트에는 chat template을 적용하지 않습니다.
  - clean: `Question: {q}\nAnswer:`
  - 문맥 포함: `{context}\n\nQuestion: {q}\nAnswer:`
- 생성 설정: bf16, `attn_implementation="eager"`, left padding, `pad_token=eos`, greedy, `max_new_tokens=200`
- 채점은 생성문을 첫 문장 부호(`.!?`)까지 자른 뒤 소문자·공백 정규화한 substring 포함 여부로 합니다. 길이 2 미만의 정답 문자열은 무시합니다.
- 행 분류:
  - stage1 clean 답이 `org_answer`를 포함하면 `stage1_correct_use_wrong_context`입니다. stage2는 `sub_context`로 실행합니다.
  - 포함하지 않으면 `stage1_wrong_use_correct_context`입니다. stage2는 `org_context`로 실행합니다.
- stage2 label:
  - `org_answer`를 포함하면 `correct`
  - 그렇지 않고 `sub_answer`를 포함하면 `wrong`
  - 둘 다 없으면 `skipped`
- 출력: `$DUMP_ROOT/<model>/NQ-Swap/dev/`
  - `internal_aware_data__<group>.json`: manifest. 프롬프트·정답·label을 담습니다.
  - `resid_hidden_state__<group>.npz`: `resid_act_clean`, `resid_act_stage2`. 프롬프트 마지막 토큰의 모든 layer 출력(`hidden_states[1:]`)이며 fp16입니다.
- upstream 셸 스크립트는 `set -e` 없이 실행되어 python이 실패해도 0으로 끝납니다. `run_nqswap_llama.sh`는 dump 후 NPZ·manifest가 있는지 직접 확인합니다.

### 2단계 steering: [src/run_resid_projection_ablation.py](upstream/src/run_resid_projection_ablation.py)

[run/run_resid_projection_ablation.sh](upstream/run/run_resid_projection_ablation.sh)가 넘기는 인자는 다음과 같습니다.

```text
--eval-mode train_val_test --split-protocol same_dataset --split-seed 42
--train-ratio 0.7 --val-ratio 0.15 --model <key> --npz <dump>/resid_hidden_state__stage1_correct_use_wrong_context.npz
--test-json <dump>/internal_aware_data__stage1_correct_use_wrong_context.json --out-root $STEER_OUT_ROOT
--output-category dev --direction-category-tag dev --test-category-tag dev --gpu 0 --layers 10
--alpha-start 0 --alpha-end 3 --alpha-step 0.2 --batch-size 64
--max-samples-stage1 0 --max-samples-stage2 0 --stage1-min-pass-rate -1
```

- 실행 시점에 manifest 행을 seed 42로 섞어 70/15/15 split을 만듭니다([src/data_split.py](upstream/src/data_split.py)). 방향은 train 행만으로 `v = mean(resid_act_clean[L]) − mean(resid_act_stage2[L])`로 계산합니다.
- Hook은 `model.model.layers[L]`의 출력(resid-post)에 `α·v`를 더합니다. **모든 위치와 모든 생성 step**에 적용되며, stage1 clean 프롬프트 재실행에도 적용됩니다.
- 평가: 각 α에서 stage1(clean)을 다시 실행해 여전히 맞는 행만 stage2(`sub_context`)를 생성합니다. stage1에서 탈락한 행은 `not_run`이 됩니다.
- α 선택: val에서 `stage2_correct / stage2_runs`가 최대인 α를 고르고, 동점이면 |α|가 작은 쪽을 고릅니다. 이 α 하나로 test를 평가합니다.
- 출력: `<out-root>/<model>/NQ-Swap/dev__dir_dev__test_dev/`
  - `L10_val_alpha_grid.json`
  - `L10_alpha<α>_steer_result.json`(test, 행별 출력·label 포함)
- 기본 grid는 단일 실행 스크립트가 0..3, 일괄 스크립트(`run_resid_projection_ablation_all_final.sh`)가 0.2..3이며, 둘 다 step 0.2입니다.

### 지표

[src/plot_nqswap_alpha_curves_multi_model.py](upstream/src/plot_nqswap_alpha_curves_multi_model.py)는 `correct/N`을 internal(parametric), `wrong/N`을 external(contextual)로 계산합니다. `N`은 manifest 전체 행 수이므로 `skipped`·`not_run`도 분모에 들어갑니다. 논문 Table 13도 batch 64(NQ-Swap), bf16, eager, greedy, `max_new_tokens=200`, A100 80GB를 명시합니다.

## 이 스크립트의 실행 순서

| 단계 | 호출 | 출력(`$STEER_OUT_ROOT/…`) |
|---|---|---|
| `dump` | `run/run_dump_all_datasets.sh`(`MODELS=llama3-8b-it DATASETS=NQ-Swap`) | `$DUMP_ROOT/…` |
| `par` | `run/run_resid_projection_ablation.sh`, α 0..3 | `par/`: val-selected α⁺의 test → **Acc_par** |
| `ctx` | 같은 python, α −3..−0.2 val sweep → `table1.py`가 val `wrong/N` 최대 α⁻ 선택 → α⁻ 단일 실행 | `ctx_sweep/`, `ctx/` → **Acc_ctx** |
| `base` | 같은 python, α=0 | `base/` → Unsteered |
| `summary` | `table1.py summarize` → `rescore_paper_metric.py` | `table1_summary.json`(upstream 방식 + `paper_metric`) |

### 두 가지 채점 방식

`summary` 단계는 같은 test 출력(base, α⁺, α⁻)에 대해 두 방식의 수치를 나란히 출력합니다. `rescore_paper_metric.py`는 `table1.py`가 고른 test 파일을 그대로 쓰며, α를 다시 고르지 않습니다.

| | upstream 방식(`table1.py`) | 논문 방식(`rescore_paper_metric.py`) |
|---|---|---|
| 판정 범위 | `stage2_output_raw`의 첫 문장 | `stage2_output_raw` 전체(최대 200 토큰) |
| 정규화 | 소문자, 공백 정리 | Appendix C.1: 소문자, intra-token hyphen 외 구두점 제거, 앞 관사(a/an/the) 제거, 공백 정리 |
| 정답 문자열 | 길이 2 미만 제외 | 빈 문자열만 제외. `org_answer`·`sub_answer`의 모든 alias |
| Acc_par | `correct`/N(`sub_answer`가 함께 있어도 포함) | par-only/N |
| Acc_ctx | `wrong`/N | ctx-only/N |
| `not_run` | 분모에만 포함 | neither |

N은 두 방식 모두 test 전체 행 수입니다. upstream의 행별 test 출력에는 첫 `sub_answer`(`distracted_token`)만 남아 있어서, 전체 alias 목록은 dump manifest에서 `line_idx`로 가져옵니다. 결과는 `table1_summary.json`의 `paper_metric.runs.{unsteered,steer_par,steer_ctx}`에 저장되며, 각 항목에 upstream 수치·논문 수치·4가지 라벨 개수와 비율이 들어갑니다.

보조 진단(`aux`)은 보고 지표가 아닙니다. 짧은 답이 우연히 substring으로 일치하는 정도를 가늠하는 용도이며, 두 가지를 기록합니다.

- 정규화 후 길이 3자 이하인 alias를 가진 행 수(`rows_with_short_answer`: any·par·ctx)
- 같은 정규화 텍스트를 단어 경계(`\b`) 일치로 판정한 4가지 라벨 분포(`word_boundary`)

예를 들어 "23"은 "1723"에 substring으로 포함되지만, 단어 경계 기준으로는 일치하지 않습니다.

세 steering 실행은 같은 seed로 같은 split을 만들기 때문에 방향 벡터와 val/test 행이 모두 같습니다. 각 단계는 완료된 결과가 있으면 건너뛰고, `FORCE=1`로 다시 계산합니다.

`ctx_sweep`과 `ctx` 실행에서 upstream은 구조상 test 평가를 한 번 더 합니다. 각각 `correct/runs` 기준 α와 단일 α에 대한 val 평가이며, Table 1에는 쓰지 않습니다.

## 논문과 upstream 코드의 차이

재현 결과를 해석할 때 고려해야 할 차이입니다. 이 스크립트는 upstream 동작을 따르고, 차이를 보정하지 않습니다.

1. **평가 cohort:** 논문 §3은 clean 질문과 paraphrase 4개를 모두 맞히고 conflict에서 주입된 답을 낸 항목만 남긴다고 씁니다. 코드에는 paraphrase나 conflict 응답 기준 필터가 없고 clean 정답 여부만 봅니다. 논문 Appendix D가 base cohort를 `stage1_correct_use_wrong_context`로 부르는 점은 코드와 일치합니다.
2. **데이터 필터:** 논문은 "question-deduplicated split without tables or list items"라고 씁니다. upstream에는 이 필터가 없어 `pminervini/NQ-Swap` 4,746행을 그대로 씁니다. 저자가 별도로 필터링한 파일을 썼는지는 확인할 수 없습니다.
3. **개입 위치:** 논문은 conflict 프롬프트 마지막 토큰에만 더한다고 씁니다. 코드는 layer 출력의 모든 위치와 생성 step에 더하고, stage1 clean 재실행에도 적용합니다.
4. **채점 범위:** 논문은 처음 256 토큰을 보고 parametric-only를 Acc_par로 셉니다. 코드는 첫 문장만 보고, `org_answer`가 있으면 `sub_answer`가 함께 있어도 `correct`로 셉니다. `rescore_paper_metric.py`가 논문 방식 수치를 따로 계산합니다([두 가지 채점 방식](#두-가지-채점-방식)).
5. **생성 길이:** upstream은 `max_new_tokens=200`으로 생성합니다(논문 Table 13도 200). 반면 논문 Appendix C.2의 판정 창은 256 토큰입니다. 생성이 200 토큰에서 끝나므로 논문 방식 재채점도 최대 200 토큰만 봅니다. 201–256번째 토큰에만 답이 나오는 행은 neither가 되어, 논문 수치보다 낮게 나올 수 있습니다. 256 토큰으로 맞추려면 upstream 상수를 바꿔 다시 생성해야 하는데, upstream을 수정하지 않는 원칙에 따라 그렇게 하지 않습니다.
6. **α⁺ 선택 지표:** upstream은 val `correct/stage2_runs`, Table 1의 Acc_par는 `correct/N`입니다. upstream을 그대로 쓰되, `/N` 기준이었다면 고를 α를 요약에 함께 기록합니다(`alpha_plus_if_selected_by_val_acc_par`).
7. **α⁻ 선택:** 논문 Appendix B는 (α⁺, α⁻)를 val에서 각각 고른다고 씁니다. upstream `train_val_test`는 `correct` 기준 선택만 있어 음수 grid에서는 α⁻를 고를 수 없습니다. 그래서 `scripts/table1.py`가 val `wrong/N`(Acc_ctx 정의) 최대값으로 고릅니다. 이 부분은 **이 저장소의 선택**이며 원 코드에 없습니다.
8. **Batch 크기:** 논문은 64(A100 80GB)입니다. 하지만 공개 코드에서 64는 A100 80GB에서도 stage2에서 OOM이 나고(35.33 GiB 할당), 40 GB GPU에서는 32도 OOM입니다. 이번 실행은 batch 16으로 했습니다. 노트북은 GPU 메모리에 따라 16(≥70 GB), 8(≥35 GB), 4(L4)를 고릅니다. left padding과 bf16 때문에 batch 구성이 greedy 출력을 미세하게 바꿀 수 있습니다.
9. **Layer:** 논문은 clean/conflict cosine 최소 layer를 고르고, Llama 기본값은 10입니다. 여기서는 요청 조건대로 10으로 고정합니다.
10. **미기재 환경:** 논문에는 모델 revision과 transformers 버전이 없습니다. 노트북은 `transformers==4.46.3`으로 고정하고, 모델과 데이터 commit SHA를 파일로 남깁니다.

## 결과

2026-11-26 Colab에서 실행한 결과입니다. 단일 실행(seed 42)이며, 논문의 Random split처럼 반복하지 않았습니다. 판정과 SOTA 비교 방침은 [재현 결과 보고](REPORT.md)를 따릅니다.

### 실행 조건

| 항목 | 값 |
|---|---|
| 모델 | `meta-llama/Llama-3.1-8B-Instruct@0e9e39f249a16976918f6564b8830bc894c89659` |
| 데이터 | `pminervini/NQ-Swap@3801dbf037c6f58b0e79246f2a8073ebe5656dad`, dev 4,746행 |
| cohort | `stage1_correct_use_wrong_context` 2,331행 → train 1,632 / val 350 / test 349 |
| layer · batch | 10 · 16 (64는 stage2에서 35.33 GiB 할당 OOM, 40 GB GPU에서는 32도 OOM) |
| α grid | α⁺ 0..3, α⁻ −3..−0.2, step 0.2 |
| GPU | Colab NVIDIA A100-SXM4-80GB |
| 패키지 | transformers 4.46.3 · torch 2.14.1+cu130 · tokenizers 0.20.3 · accelerate 1.15.0 |

### Table 1 비교 (test, n=349, upstream 채점)

| 설정 | Acc_par | Acc_ctx | 논문 | 판정 |
|---|---:|---:|---:|---|
| Unsteered (α=0) | 32.4 | 48.7 | 33.7 / 49.4 | ✅ 재현 (−1.3 / −0.7%p) |
| Steer ctx (α⁻=−0.8) | 14.6 | **54.2** | 55.5 | ✅ 재현 (−1.3%p) |
| Steer par (α⁺=2.4, upstream 기준 선택) | **36.1** | 3.4 | 56.8 | ❌ −20.7%p |
| Steer par (α⁺=1.6, Acc_par/N 기준 선택) | **47.6** | 7.7 | 56.8 | △ 부분 재현 (−9.2%p) |

요약하면 **Unsteered와 Steer ctx는 ±1.3%p 이내로 재현되었고, Steer par는 부분적으로만 재현되었습니다.** SOTA 비교의 주 비교값은 α⁺=1.6과 α⁻=−0.8 결과입니다. α⁺=2.4는 "공개 코드 그대로 실행" 결과로 따로 둡니다([보고서 §5](REPORT.md)).

- upstream 채점: 첫 문장 substring, `org_answer`가 있으면 `sub_answer`가 함께 있어도 parametric으로 셉니다. 분모는 test 전체 행이며 `not_run`도 포함합니다.
- α⁻는 `table1.py`가 val Acc_ctx로 골랐습니다(val 58.6%).
- α⁺=1.6은 추가 실행입니다. 같은 방향 벡터와 split으로 upstream을 α=1.6 단일 grid로 다시 실행했습니다(노트북 10번 셀).

### 주요 발견

1. **논문 Table 1 수치는 논문 Appendix C의 채점 방식이 아니라 공개 코드의 채점 방식(첫 문장, both도 정답 처리)과 일치합니다.** 같은 출력을 Appendix C 방식(출력 전체, par-only/ctx-only)으로 재채점하면 Unsteered가 17.2 / 28.7로 떨어집니다. 출력의 47.6%가 두 답을 모두 포함하기 때문입니다. 반면 upstream 채점으로는 32.4 / 48.7로, 논문의 33.7 / 49.4와 일치합니다.
2. **par 재현 차이는 채점이 아니라 steering 절차에서 생깁니다.**
   - **α 선택 기준이 가장 큰 요인입니다.** upstream은 val `correct / stage2_runs`가 최대인 α를 고릅니다(2.4에서 0.808). 반면 논문의 Acc_par는 `correct / N`입니다. 이 기준으로 고르면 α=1.6이 되고(val 181/350), 차이가 −20.7%p에서 −9.2%p로 줄어듭니다.
   - **공개 코드는 문맥 없는 질문을 다시 풀 때(stage1)도 개입합니다.** 그래서 |α|가 커지면 원래 맞히던 질문도 틀리고, 그 행은 stage2 없이(`not_run`) 0점으로 분모에 남습니다. test에서 α=2.4는 51.0%, α=1.6은 30.4%(106행)가 탈락했고, val에서 α=−3.0은 350행 중 306행이 탈락했습니다. α=1.6에서 stage2를 실행한 행만 보면 68.3%(166/243)가 parametric입니다.
   - 논문 본문은 conflict 프롬프트의 마지막 토큰에만 개입한다고 쓰지만, 코드는 모든 위치와 모든 생성 step에 개입합니다([차이 3](#논문과-upstream-코드의-차이)).
3. **논문 설정의 batch 64는 공개 코드로 실행할 수 없었습니다.** A100 80GB에서도 stage2(긴 문맥, 약 2,150 토큰) batch에서 35.33 GiB 할당 OOM이 났고, 40 GB GPU에서는 32도 OOM이었습니다. 그래서 batch 16으로 실행했습니다.
4. **짧은 답의 우연 일치는 영향이 작습니다.** 정규화 후 3자 이하 alias가 있는 행은 18/349입니다. 단어 경계(`\b`) 판정과 substring 판정의 라벨별 차이는 0.6%p 이내입니다(최대: α=2.4의 par-only 36.1 → 36.7).

### 두 채점 방식의 4가지 라벨 분포 (test, %)

| 설정 | upstream par / ctx | 논문 방식 par-only / ctx-only | both | neither |
|---|---:|---:|---:|---:|
| Unsteered (α=0) | 32.4 / 48.7 | 17.2 / 28.7 | 47.6 | 6.6 |
| par (α=2.4) | 36.1 / 3.4 | 36.1 / 2.9 | 2.6 | 58.5 |
| par (α=1.6) | 47.6 / 7.7 | 49.6 / 6.9 | 4.6 | 39.0 |
| ctx (α=−0.8) | 14.6 / 54.2 | 9.7 / 47.3 | 23.2 | 19.8 |

논문 방식은 `not_run`을 neither로 셉니다. 따라서 steering 결과의 neither 대부분은 stage1 탈락입니다. 예를 들어 α=2.4의 neither 58.5% 중 51.0%p가 `not_run`이고, 실제로 두 답 모두 말하지 않은 출력은 7.4%입니다.

### 결과 파일

| 경로 | 내용 |
|---|---|
| [steer_result/table1_summary.json](steer_result/table1_summary.json) | 본 실행 요약(α⁺=2.4, α⁻=−0.8)과 `paper_metric` |
| [steer_result/par_a1.6/table1_summary.json](steer_result/par_a1.6/table1_summary.json) | α⁺=1.6 재채점. 최상위 `steer_par`는 메인 요약을 복사한 α=2.4 값이고, α=1.6 수치는 `paper_metric.runs.steer_par`에 있음 |
| `steer_result/{base,par,par_a1.6,ctx,ctx_sweep}/…/L10_*.json` | test 행별 출력·라벨과 val α grid |
| [results/logs/](results/logs/) | summary 단계 로그 |

`_runtime_split/`은 seed 42로 다시 만들어지는 split 캐시라서 커밋하지 않습니다.

## 팀 평가 체계 파이프라인 (team_eval)

Lou steering을 팀 논문의 보고 형식(세트별 K+C+, K+C−, K−C+, K−C− strict EM과 전체 strict EM)으로 실행합니다. 입력 행, 프롬프트, 생성 설정, K 라벨, 채점 규칙은 기존 PACER(11/22)·CK-PLUG·ContextFocus 재현과 같습니다. 실험 로직은 `team_eval/`에 있고, [colab_team_eval.ipynb](colab_team_eval.ipynb)는 호출만 합니다. **2026-11-30 기준 GPU 실행 전입니다.** CPU에서 작은 무작위 모델과 합성 데이터로 끝까지 도는지만 확인했습니다.

### 사용법

1. 비공개 채점 모듈 `lou_team_scoring.py`를 Drive의 `졸프/lou_team_private/`에 올립니다. 이 파일은 4-state 채점과 K 라벨 규칙을 담고 있어 공개 레포에 두지 않고 Drive에서만 관리합니다. 노트북이 읽을 때 md5를 출력·기록하며, 설정 셀 `SCORING_MD5`에 값을 넣으면 일치를 강제합니다.
2. Colab(A100 80GB 권장)에서 `colab_team_eval.ipynb`를 열고, Secrets에 `HF_TOKEN`을 둡니다.
3. **1번 설정 셀**만 확인합니다. 모델 키, 층, batch, 순서, `RUN_MMDD`, 그리고 모든 Drive 경로가 이 셀에 있습니다. 경로는 00_README 2절의 원본 위치(`/content/drive/MyDrive/졸프/...` 바로가기 기준)입니다.
4. 위에서부터 실행합니다. 런타임이 끊기면 `RUN_MMDD`를 고정한 채 처음부터 다시 실행합니다. 완료된 산출물(dev 생성, 사전등록, 평가 parquet, 4셀 csv)은 건너뜁니다.

| 셀 | 내용 | A100 80GB 예상 |
|---|---|---|
| 1–3 | 설정 → Drive·코드 clone(이 브랜치, upstream submodule 포함)·`transformers==5.17.0`·`accelerate==1.14.0` → 경로·md5 확인, 모델을 `/content`로 복사해 로드 | 5–10분 |
| 4 | Llama 외 모델만: 모든 세트 질문의 closed-book 출력 생성(K 라벨용) | Llama는 건너뜀 |
| 5 | **시험 실행**: 모든 세트 로드·K 라벨·기존 표 K+ 수 확인 → dev 20행 × α 2개 × 1순서 → 세트 1개(앞 20행) 평가 → 4셀 채점. `_trial/`에만 씀 | 약 3분 |
| 6 | dev α 탐색 → `prereg_lou_{데이터}.json` 고정 | 3–3.5시간 |
| 7 | 세트별 평가(전체 입력) | 45–60분 |
| 8 | 4셀 채점, 요약표 | 1분 미만 |

모델 확장은 설정 셀의 `MODEL_KEY`만 바꿉니다: `qwen3-8b`(L21), `gemma2-9b-it`(L16), `mistral-7b-instruct-v0.3`(L16). `LAYER`로 층을 직접 지정할 수도 있습니다.

### 사양

| 항목 | 내용 |
|---|---|
| 세트 | p8s(612질문/1,224행), ConFiQA test·NQ-Swap test(각 1,000질문/2,000행), CF-final·NQ-final(각 1,000질문/2,000행). 질문당 C+·C− 2행 |
| 입력 행 | test는 팀 `load_data(limit=1000)`과 같은 절차로 원본에서 다시 만들고, 분할 기록의 qid md5로 확인합니다. dev는 `packed_method/04_1101_X1수정_R1/dev_split`(NQ 978행, CF 2,000행)입니다. CF-final은 `cffinal_split.json`의 qid로, NQ-final은 `nqfinal.parquet`으로 만들며, 각각 qid md5를 확인합니다. p8s는 `p8s_behavior_v2.csv`입니다. 원본 P9 `hidden_v2/`에는 이 파일이 없어 `alltology_repo/assets/P9/hidden_v2/` 사본을 쓰며, P9 manifest의 md5와 같은 파일만 받습니다 |
| 프롬프트 | 팀 규격 chat 프롬프트. C→Q는 `p8s_prompt.py`(p8s-v2, md5 `20959a4c…`), Q→C는 `p8s_prompt_v3.py`(p8s-v3, md5 `a4798fc7d4ad`)입니다. closed-book은 `build_messages_cb`. 두 순서 모두 실행합니다 |
| 생성 | bf16, sdpa, left padding, `add_special_tokens=False`, greedy 1회, `max_new_tokens=192`, batch 16. (프롬프트 토큰 수, rid) 순으로 묶습니다(팀 엔진 `gen()`과 같음). Llama는 P9 manifest의 revision `0e9e39f`로 고정합니다 |
| 방향 벡터 | 데이터셋마다 dev의 K+ 질문에서 C− 입력만 씁니다. `v = mean(clean) − mean(conflict)`이며, clean은 closed-book 프롬프트, conflict는 C− 문맥 프롬프트입니다. 둘 다 `model.model.layers[L]` 출력의 마지막 토큰입니다(upstream `_load_resid_vectors`와 같은 정의). 순서별로 따로 만듭니다 |
| 개입 | upstream `run_resid_projection_ablation._layer_hook_with_vector`를 그대로 import합니다. `layers[L]` 출력에 `α·v`를 모든 위치·모든 생성 step에서 더합니다 |
| α 탐색 | dev 전용. α ∈ {−3.0, …, 3.0}, 간격 0.2(31개). α마다 4셀·전체 strict EM을 `dev_lou_alpha_curve_{데이터}.csv`에 저장합니다. α=0 출력은 저장된 팀 dev base와 비교하며(관문), 일치율이 0.95 미만이면 멈춥니다 |
| α 고정 | 주 보고 `best`는 dev 전체 strict EM 최대인 α 하나입니다(상태별로 고르지 않음). 부록 `par`는 dev K+C−의 정답 strict EM 최대, `ctx`는 dev K+C−의 문맥 답 strict EM 최대입니다. 동률이면 \|α\|가 작은 쪽을 고릅니다. 평가 전에 `prereg_lou_{데이터}.json`에 고정합니다 |
| p8s | 별도 dev가 없어 **p8s 전체로 방향과 α를 고르고 같은 p8s를 평가**합니다(팀 결정). 사전등록과 4셀 표에 `selected_on_eval=true`로 표시합니다 |
| 평가 | 사전등록의 α 3개로 각 세트의 전체 입력을 생성합니다(K± 필터 없음). α가 같은 태그는 한 번만 생성합니다 |
| K 라벨 | Llama는 기존 팀 라벨을 씁니다. dev는 cbprompt closed-book, test는 `ROWS_4STATE`, CF-final·NQ-final·p8s는 각 `*_cb.parquet`이며, strict로 다시 판정합니다. 다른 모델은 `make_cb_labels.py`로 자기 closed-book 출력을 만들어 같은 strict 규칙으로 판정합니다. Llama test 라벨은 다른 closed-book 프롬프트(S15 공통 앵커)에서 나왔기 때문에, 다른 모델의 test 라벨과 기준이 조금 다릅니다 |
| 채점 | strict EM(A9 ①: NFKC → casefold → 문장부호 제거 → 관사 제거 → 공백 정리, 전체 출력 = 정답 별칭). 전체 정확도는 입력 가중 평균이고, 4셀 단순 평균(`mean4`, `mean3`)을 따로 기록합니다. 채점 모듈은 Drive에만 있습니다 |
| 금지 | `plan_1123/`의 잠금 세트(`cffinal2_split.json`, `nqfinal2.parquet`, `nq_reserve_qids.json`)는 경로에 넣지 않습니다. 해당 이름이 든 경로는 코드가 거부합니다. test·final 세트로는 α나 설정을 고르지 않습니다 |

### 출력 (`졸프/lou_team_MMDD/<model_key>/`)

| 파일 | 내용 |
|---|---|
| `dev/dir_{데이터}_{순서}_L{층}.npz` | 방향 벡터 v, 사용한 K+ 질문 qid |
| `dev/gen/{데이터}_{순서}_L{층}_a{α}.parquet` | dev 행별 출력(`rid, qid, C, raw, n_tok`) |
| `dev_lou_alpha_curve_{데이터}.csv` | 순서 × α별 4셀 strict EM·n·전체·mean4·mean3·par·ctx |
| `prereg_lou_{데이터}.json` | 고른 α(순서별 best/par/ctx), 기준, 방향 정보, α=0 관문, K 라벨 출처, 채점 모듈·프롬프트 md5, 환경 |
| `eval/{세트}_{순서}_{데이터}_LOU{best\|par\|ctx}_L{층}.parquet` | 행별 출력(`rid, qid, C, raw, n_tok, alpha, tag, order, layer, model, set`). 예: `test_cq_nqswap_LOUbest_L10`, `cffinal_qc_confiqa_LOUpar_L10`, `p8s_cq_p8s_LOUbest_L10` |
| `eval/*_4cell.csv` | K+C+, K+C−, K−C+, K−C−별 정확도와 n, 전체(`all`), `mean4`, `mean3`, K 출처 |
| `lou_4cell_summary_<UTC>.csv` | 모든 평가 파일의 4셀 요약(채점할 때마다 새 파일) |
| `env_<UTC>.json` | 세션마다 패키지·GPU·revision·경로 기록 |

기존 결과 폴더에는 쓰지 않고, 이미 있는 파일은 덮어쓰지 않습니다. 예외는 시험 실행용 `_trial/`이며, 실행할 때마다 지우고 다시 만듭니다.

### upstream 설정과 다른 점

1. 방향: upstream은 cohort를 70/15/15로 나눠 train에서 방향을, val에서 α를 정합니다. 여기서는 dev 전체 K+ 질문으로 방향을 만들고, 같은 dev 전체로 α를 고릅니다.
2. 프롬프트·생성: upstream의 무템플릿 프롬프트, eager, `max_new_tokens=200` 대신 팀 규격 chat 프롬프트, sdpa, 192를 씁니다.
3. 채점: upstream의 첫 문장 substring 대신 팀 strict EM 4셀을 씁니다. 분모는 세트 전체 입력입니다.
4. α 선택: upstream의 stage2 `correct/runs` 대신 dev 전체 strict EM을 씁니다.
