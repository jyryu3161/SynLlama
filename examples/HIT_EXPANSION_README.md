# HIT Expansion 예시 가이드

## 개요

HIT Expansion(히트 확장)은 신약 개발에서 중요한 단계로, 초기에 발견된 히트 분자(hit molecule)를 기반으로 유사하지만 개선된 특성을 가질 수 있는 합성 가능한 유사체(analog)들을 생성하는 작업입니다.

SynLlama는 대규모 언어 모델을 활용하여 이 과정을 자동화하며, 다음과 같은 장점을 제공합니다:
- **합성 가능성 보장**: Enamine 빌딩 블록을 사용하여 실제로 합성 가능한 분자만 생성
- **전체 합성 경로 제공**: 각 유사체에 대한 완전한 합성 경로 제시
- **효율적인 탐색**: 높은 유사도를 유지하면서 다양한 유사체 발견

## 작동 원리

### 1단계: LLM 추론 (LLM Inference)

```
히트 분자 SMILES → SynLlama 모델 → 합성 경로 생성
```

- **입력**: 히트 분자의 SMILES 문자열
- **처리**: 학습된 Llama3 기반 모델이 역합성 분석 수행
- **출력**: 반응 템플릿과 빌딩 블록을 포함한 합성 경로

**핵심 개념**:
- 모델은 목표 분자를 더 간단한 빌딩 블록으로 분해하는 방법을 학습
- 각 단계에서 사용할 화학 반응과 필요한 출발 물질을 제안
- JSON 형식으로 구조화된 합성 경로 반환

### 2단계: Enamine 재구성 (Enamine Reconstruction)

```
LLM 합성 경로 → 빌딩 블록 검색 → 유사체 생성 → 검증
```

- **빌딩 블록 매칭**:
  - TF-IDF 기반 텍스트 유사도 검색
  - Morgan 지문 기반 구조 유사도 검색
  - 상위 k개의 유사한 Enamine 빌딩 블록 선택

- **반응 시뮬레이션**:
  - 선택된 빌딩 블록으로 제안된 반응 실행
  - SMARTS 패턴 매칭으로 반응 가능성 검증
  - 생성된 생성물의 유효성 확인

- **유사체 평가**:
  - Morgan 지문: 전체 분자 구조 유사도
  - Scaffold 유사도: 핵심 골격 구조 보존
  - Pharmacophore 유사도: 약리학적 특성 유사도

**매개변수**:
- `k`: 각 빌딩 블록에 대해 고려할 유사 분자 수 (기본값: 10)
- `n_stacks`: 유지할 합성 경로 수 (기본값: 50)

## 사용 방법

### 1. 환경 설정

```bash
# SynLlama 환경 활성화
conda activate synllama

# 예시 폴더로 이동
cd SynLlama/examples
```

### 2. 히트 분자 준비

히트 분자를 `.smi` 파일로 준비합니다 (한 줄에 하나의 SMILES):

```
# example_hits.smi
CC(C)Cc1ccc(cc1)C(C)C(O)=O
CCN(CC)C(=O)Nc1ccc(cc1)C(C)=O
c1ccc2c(c1)ccc(n2)C(=O)O
```

### 3. 스크립트 실행

```bash
python hit_expansion_example.py \
    --model_path /path/to/synllama-data/inference/model/SynLlama-1B-2M-91rxns \
    --hit_smiles_file example_hits.smi \
    --embedding_path /path/to/synllama-data/inference/reconstruction/91rxns/rxn_embeddings \
    --output_folder ./my_hit_expansion_results \
    --k 10 \
    --n_stacks 50 \
    --sample_mode greedy
```

### 4. 결과 분석

실행 후 `output_folder`에 다음 파일들이 생성됩니다:

1. **llm_inference_results.pkl**: LLM이 생성한 원시 합성 경로
2. **hit_expansion_analogs.pkl**: 재구성된 유사체 정보
3. **hit_expansion_summary.csv**: 결과 요약

## 결과 해석

### hit_expansion_summary.csv 컬럼 설명

| 컬럼명 | 설명 |
|--------|------|
| `hit_number` | 히트 분자 번호 |
| `target_smiles` | 원본 히트 분자의 SMILES |
| `top_analog_smiles` | 가장 유사한 유사체의 SMILES |
| `similarity_score` | Morgan 지문 기반 유사도 (0-1) |
| `scaffold_similarity` | 골격 구조 유사도 (0-1) |
| `pharmacophore_similarity` | 약리학적 특성 유사도 (0-1) |
| `rdkit_similarity` | RDKit 지문 기반 유사도 (0-1) |
| `num_synthesis_steps` | 합성 단계 수 |
| `num_analogs_found` | 발견된 유사체 총 개수 |

### 유사도 점수 해석

- **1.0**: 원본 분자와 동일 (완벽한 재구성)
- **0.8-0.99**: 매우 유사한 유사체 (약간의 구조 변화)
- **0.6-0.79**: 중간 정도 유사 (핵심 골격은 유지)
- **< 0.6**: 구조적으로 다소 차이가 있음

## 매개변수 튜닝 가이드

### Hit Expansion을 위한 권장 설정

일반적인 합성 계획과 달리, hit expansion에서는 더 넓은 화학 공간을 탐색하기 위해 다음 설정을 권장합니다:

```bash
--k 10          # 더 많은 빌딩 블록 후보 고려 (기본: 5)
--n_stacks 50   # 더 많은 합성 경로 유지 (기본: 25)
```

### Sampling Mode 선택

- **greedy**: 가장 확률이 높은 경로만 선택 (빠르고 안정적)
- **frugal**: 적은 수의 샘플로 다양성 확보
- **high_only**: 높은 다양성 (더 많은 유사체 발견 가능)

## 실제 사용 예시

### 예시 1: 기본 Hit Expansion

```bash
python hit_expansion_example.py \
    --model_path ../synllama-data/inference/model/SynLlama-1B-2M-91rxns \
    --hit_smiles_file hits.smi \
    --embedding_path ../synllama-data/inference/reconstruction/91rxns/rxn_embeddings \
    --output_folder ./results
```

### 예시 2: 더 많은 유사체 탐색

```bash
python hit_expansion_example.py \
    --model_path ../synllama-data/inference/model/SynLlama-1B-2M-115rxns \
    --hit_smiles_file hits.smi \
    --embedding_path ../synllama-data/inference/reconstruction/115rxns/rxn_embeddings \
    --output_folder ./results_extensive \
    --k 15 \
    --n_stacks 100 \
    --sample_mode high_only
```

## 워크플로우 다이어그램

```
┌─────────────────────┐
│   히트 분자 입력    │
│   (SMILES 파일)     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   LLM 추론          │
│   (SynLlama 모델)   │
│   - 역합성 분석     │
│   - 경로 생성       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Enamine 재구성      │
│ - BB 검색 (k개)     │
│ - 반응 시뮬레이션   │
│ - 유사체 생성       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   유사체 평가       │
│   - 유사도 계산     │
│   - 경로 검증       │
│   - 순위 결정       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   결과 출력         │
│   - CSV 요약        │
│   - 합성 경로       │
└─────────────────────┘
```

## 주요 기술적 특징

### 1. 멀티 GPU 지원
- 여러 GPU를 사용하여 병렬 추론 가능
- 자동으로 작업을 GPU에 분산

### 2. 멀티프로세싱 최적화
- CPU 코어를 활용한 재구성 알고리즘 병렬화
- 대량의 히트 분자도 효율적으로 처리

### 3. 화학적 유효성 검증
- RDKit을 사용한 SMILES 유효성 검사
- SMARTS 패턴 매칭으로 반응 가능성 확인
- 생성물 검증 및 필터링

## 문제 해결

### 일반적인 문제

1. **유사체가 생성되지 않음**
   - `k`와 `n_stacks` 값을 늘려보세요
   - 다른 `sample_mode`를 시도해보세요

2. **메모리 부족 오류**
   - 배치 크기를 줄이거나 GPU 수를 늘리세요
   - `n_stacks` 값을 감소시켜보세요

3. **느린 실행 속도**
   - GPU가 올바르게 감지되었는지 확인하세요
   - 멀티프로세싱이 활성화되어 있는지 확인하세요

## 참고 문헌

이 코드는 다음 논문을 기반으로 합니다:

```bibtex
@misc{sun_synllama_2025,
    title = {SynLlama: Generating Synthesizable Molecules and Their Analogs with Large Language Models},
    url = {http://arxiv.org/abs/2503.12602},
    doi = {10.48550/arXiv.2503.12602},
    publisher = {arXiv},
    author = {Sun, Kunyang and Bagni, Dorian and Cavanagh, Joseph M. and Wang, Yingze and Sawyer, Jacob M. and Gritsevskiy, Andrew and Head-Gordon, Teresa},
    year = {2025}
}
```

## 라이선스

MIT License - 자세한 내용은 프로젝트의 LICENSE 파일을 참조하세요.
