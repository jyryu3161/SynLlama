#!/bin/bash

# Hit Expansion 실행 스크립트
# 이 스크립트는 SynLlama를 사용한 Hit Expansion의 전체 워크플로우를 실행합니다.

# 사용법:
# ./run_hit_expansion.sh

echo "=========================================="
echo "SynLlama Hit Expansion 시작"
echo "=========================================="

# 경로 설정 (실제 환경에 맞게 수정 필요)
MODEL_PATH="../synllama-data/inference/model/SynLlama-1B-2M-91rxns"
EMBEDDING_PATH="../synllama-data/inference/reconstruction/91rxns/rxn_embeddings"
HIT_SMILES_FILE="example_hits.smi"
OUTPUT_FOLDER="./hit_expansion_results"

# 필수 파일 확인
if [ ! -f "$HIT_SMILES_FILE" ]; then
    echo "오류: $HIT_SMILES_FILE 파일을 찾을 수 없습니다."
    echo "example_hits.smi 파일을 생성하거나 다른 SMILES 파일을 지정하세요."
    exit 1
fi

# 모델 경로 확인
if [ ! -d "$MODEL_PATH" ]; then
    echo "경고: 모델 경로 $MODEL_PATH 를 찾을 수 없습니다."
    echo "다음 링크에서 모델을 다운로드하세요:"
    echo "https://figshare.com/s/39a37d31cea2c190498d"
    echo ""
    read -p "계속하시겠습니까? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Hit Expansion 실행
echo ""
echo "Hit Expansion 실행 중..."
echo "모델: $MODEL_PATH"
echo "입력 파일: $HIT_SMILES_FILE"
echo "출력 폴더: $OUTPUT_FOLDER"
echo ""

python hit_expansion_example.py \
    --model_path "$MODEL_PATH" \
    --hit_smiles_file "$HIT_SMILES_FILE" \
    --embedding_path "$EMBEDDING_PATH" \
    --output_folder "$OUTPUT_FOLDER" \
    --k 10 \
    --n_stacks 50 \
    --sample_mode greedy

# 실행 결과 확인
if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "Hit Expansion 완료!"
    echo "=========================================="
    echo "결과 파일 위치: $OUTPUT_FOLDER"
    echo ""
    echo "생성된 파일:"
    ls -lh "$OUTPUT_FOLDER"
    echo ""
    echo "결과 요약을 확인하려면 다음 파일을 열어보세요:"
    echo "$OUTPUT_FOLDER/hit_expansion_summary.csv"
else
    echo ""
    echo "=========================================="
    echo "오류: Hit Expansion 실행 중 문제가 발생했습니다."
    echo "=========================================="
    exit 1
fi
