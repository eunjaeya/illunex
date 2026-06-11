import os
import pandas as pd
import ollama
import time

# ======================================
# 1️⃣ Ollama 서버 주소 설정
# ======================================
# 기본값: 127.0.0.1:11434
os.environ['OLLAMA_HOST'] = '127.0.0.1:11436'

# ======================================
# 2️⃣ Ollama 서버 연결 확인 함수
# ======================================
def check_ollama_connection():
    try:
        models = ollama.list()  # Ollama 패키지에서 list() 호출
        print(" Ollama 서버 연결 성공")
        print("사용 가능한 모델:", models)
        return True
    except Exception as e:
        print(f" Ollama 서버 연결 실패: {e}")
        print("ollama serve가 켜져 있는지 확인하세요.")
        return False

# ======================================
# 3️⃣ 공급기업 텍스트 개선 함수
# ======================================
def improve_supplier_text_dict_prompt(excel_file, selected_columns, output_file):
    """
    공급기업 텍스트를 개선하고 엑셀로 저장
    - excel_file: 입력 CSV/Excel 파일 경로
    - selected_columns: 개선에 사용할 컬럼 리스트
    - output_file: 저장할 Excel 파일 경로
    """
    if not check_ollama_connection():
        return None

    # 데이터 로드
    if excel_file.endswith('.xlsx'):
        df = pd.read_excel(excel_file)
    else:
        df = pd.read_csv(excel_file)

    # 공급기업만 필터링
    supplier_df = df[df['기업 유형'] == '공급기업'].copy()
    print(f"📦 공급기업 {len(supplier_df)}개 처리 시작")

    improved_texts = []

    for index, row in supplier_df.iterrows():
        # 딕셔너리로 컬럼값 수집
        info_dict = {col: str(row[col]) for col in selected_columns if pd.notna(row.get(col))}

        # 빈 딕셔너리면 건너뜀
        if not info_dict:
            improved_texts.append("")
            continue

        # Ollama 프롬프트
        prompt = f"""
        다음은 공급기업의 정보입니다. 주어진 정보를 바탕으로 자연스럽고 유의미한 한국어 문장을 만들어 주세요.

        정보: {info_dict}

        요구사항:
        - 문장이 자연스러울 것
        - 검색 및 추천 시스템에 적합할 것
        - 생략되는 부분이 거의 없고 명확할 것
        """

        try:
            response = ollama.chat(
                model='',                     #원하는 모델 직접 입력 
                messages=[{'role': 'user', 'content': prompt}],
                stream=False
            )
            improved_texts.append(response['message']['content'])
        except Exception as e:
            print(f"⚠ 오류 발생: {e}")
            improved_texts.append("")

        print(f"[{len(improved_texts)}/{len(supplier_df)}] 완료")
        time.sleep(0.5)  # 너무 빠른 요청 방지용

    # 결과 저장
    supplier_df['개선된_텍스트'] = improved_texts
    supplier_df.to_excel(output_file, index=False)
    print(f"✅ 결과 저장 완료: {output_file}")

    return supplier_df

# ======================================
# 4️⃣ 실행 예시
# ======================================
if __name__ == "__main__":
    columns_to_merge = [
        '기업소개', '한줄소개', '키워드', '주제품명', '표준산업',
        '인증명', '상 이름', '특허 제목', '제품명1', '솔루션명1', 'idx유형'
    ]

    input_file = r"C:\Users\samsung\Desktop\ollama\공급기업_idx_tail_포함.xlsx"
    output_file = r"C:\Users\samsung\Desktop\ollama\공급기업_개선결과_딕셔너리버전.xlsx"

    improve_supplier_text_dict_prompt(input_file, columns_to_merge, output_file)
