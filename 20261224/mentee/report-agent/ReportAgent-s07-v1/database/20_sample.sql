\encoding UTF8
WITH item AS (
 INSERT INTO reports(category_id, overview)
 VALUES (2,'격리된 연습 환경에서 문서 검색과 보고서 보존 여부를 점검했다.') RETURNING report_id
)
INSERT INTO daily_work_reports(report_id,title,author,content,work_date,progress,blockers)
SELECT report_id,'SAMPLE-01','demo','이 글은 수신자 전용 예시입니다. 새 보고서를 등록하고 다시 시작한 뒤 같은 번호로 조회해 보세요.','2026-12-24','준비 완료','' FROM item;
