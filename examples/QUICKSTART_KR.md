# Hit Expansion 빠른 시작 가이드

## 5분 안에 시작하기

### 1단계: 필수 요구사항 확인

```bash
# Conda 환경 활성화
conda activate synllama

# 예시 폴더로 이동
cd SynLlama/examples
```

### 2단계: 모델 다운로드

SynLlama 모델과 데이터를 다운로드하세요:
- 링크: https://figshare.com/s/39a37d31cea2c190498d
- 다운로드 후 압축 해제하여 `synllama-data` 폴더 생성

### 3단계: 히트 분자 준비

제공된 예시 파일 사용:
```bash
cat example_hits.smi
```

또는 자신의 히트 분자 준비:
```bash
# 한 줄에 하나의 SMILES 입력
echo "CC(C)Cc1ccc(cc1)C(C)C(O)=O" > my_hits.smi
echo "CCN(CC)C(=O)Nc1ccc(cc1)C(C)=O" >> my_hits.smi
```

### 4단계: Hit Expansion 실행

#### 방법 1: 쉘 스크립트 사용 (가장 간단)

```bash
./run_hit_expansion.sh
```

#### 방법 2: Python 스크립트 직접 실행

```bash
python hit_expansion_example.py \
    --model_path ../synllama-data/inference/model/SynLlama-1B-2M-91rxns \
    --hit_smiles_file example_hits.smi \
    --embedding_path ../synllama-data/inference/reconstruction/91rxns/rxn_embeddings \
    --output_folder ./hit_expansion_results
```

### 5단계: 결과 확인

```bash
# 요약 결과 확인
cat hit_expansion_results/hit_expansion_summary.csv

# 또는 스프레드시트 프로그램으로 열기
# LibreOffice, Excel 등에서 CSV 파일 열기
```

## 결과 예시

```csv
hit_number,target_smiles,top_analog_smiles,similarity_score,num_synthesis_steps,num_analogs_found
1,CC(C)Cc1ccc(cc1)C(C)C(O)=O,CC(C)Cc1ccc(cc1)C(C)C(=O)O,0.9850,3,47
2,CCN(CC)C(=O)Nc1ccc(cc1)C(C)=O,CCN(CC)C(=O)Nc1ccc(C)cc1C(C)=O,0.9523,4,32
```

### 결과 해석

- **similarity_score**: 1.0에 가까울수록 원본과 유사
- **num_synthesis_steps**: 합성에 필요한 반응 단계 수
- **num_analogs_found**: 발견된 합성 가능한 유사체 수

## 고급 사용법

### 더 많은 유사체 찾기

```bash
python hit_expansion_example.py \
    --model_path ../synllama-data/inference/model/SynLlama-1B-2M-91rxns \
    --hit_smiles_file example_hits.smi \
    --embedding_path ../synllama-data/inference/reconstruction/91rxns/rxn_embeddings \
    --output_folder ./results_more_analogs \
    --k 15 \
    --n_stacks 100
```

### 다양한 유사체 탐색

```bash
python hit_expansion_example.py \
    --model_path ../synllama-data/inference/model/SynLlama-1B-2M-91rxns \
    --hit_smiles_file example_hits.smi \
    --embedding_path ../synllama-data/inference/reconstruction/91rxns/rxn_embeddings \
    --output_folder ./results_diverse \
    --sample_mode high_only
```

## 매개변수 설명

| 매개변수 | 설명 | 기본값 | 추천값 (Hit Expansion) |
|---------|------|--------|----------------------|
| `--k` | 고려할 빌딩 블록 수 | 5 | 10-15 |
| `--n_stacks` | 유지할 합성 경로 수 | 25 | 50-100 |
| `--sample_mode` | 샘플링 모드 | greedy | greedy 또는 high_only |

## 문제 해결

### GPU 메모리 부족
```bash
# 더 작은 배치로 실행
# 또는 CPU만 사용
CUDA_VISIBLE_DEVICES="" python hit_expansion_example.py ...
```

### 유사체가 생성되지 않음
```bash
# k와 n_stacks 값 증가
python hit_expansion_example.py ... --k 20 --n_stacks 100
```

### 파일을 찾을 수 없음
```bash
# 모델 경로 확인
ls -la ../synllama-data/inference/model/

# 상대 경로 대신 절대 경로 사용
python hit_expansion_example.py \
    --model_path /full/path/to/synllama-data/inference/model/SynLlama-1B-2M-91rxns \
    ...
```

## 다음 단계

1. **결과 분석**: `hit_expansion_summary.csv`에서 유망한 유사체 확인
2. **합성 경로 검토**: 각 유사체의 합성 가능성 평가
3. **추가 필터링**: 약리학적 특성, ADME 예측 등으로 후보 좁히기
4. **실험 계획**: 선택된 유사체의 합성 및 테스트 계획

## 도움말

더 자세한 정보는 다음을 참조하세요:
- 상세 가이드: `HIT_EXPANSION_README.md`
- 프로젝트 README: `../README.md`
- 논문: https://arxiv.org/abs/2503.12602
