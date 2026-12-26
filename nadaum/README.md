# 나다움세권 데일리 리서치 · 발행 구조

공개 프로젝트: https://seniorlifebusiness.vercel.app/nadaum.html
특정 일자: https://seniorlifebusiness.vercel.app/nadaum.html?date=YYYYMMDD

1. 기존 공개 원문·사례를 확인하고 새로운 날짜의 UTF-8 `nadaum/YYYYMMDD.json`을 만든다.
2. 첫 3건은 TOP 3, 나머지 7건은 사례 순서. 여섯 카테고리: 취향, 라이프스타일, 지역사회, 어울림, 자기다움, 유산. 사실과 계획·시사점을 분리한다. 10건을 충족하지 못하면 실제 확인된 기사만 유지하고 `coverage`로 범위를 설명한다.
3. 저장소 루트에서 `python3 nadaum/render.py nadaum/YYYYMMDD.json nadaum/YYYYMMDD.pdf`로 PDF와 요약 PNG를 작성한다. 매일 주제에 맞는 승인된 일러스트를 사용해 `python3 nadaum/daily_visuals.py nadaum/YYYYMMDD.json <art.webp> nadaum`으로 대표 카드, TOP3, 인용 카드를 만든다. 두 스크립트는 한국어 Noto Sans CJK 폰트가 필요하며 PDF는 reportlab, fontTools, pypdf, PyMuPDF, 이미지 렌더는 Pillow를 사용한다. 날짜별 우선 주제와 원고 문구는 선택 `visual` 필드로 지정한다. 그림은 무단 수집하지 않는다. 한글 가독성, 원문 링크, 실제 날짜, 제안과 사실의 구분을 검수한다.
4. 저장소 루트에서 `python3 nadaum/publish.py nadaum/YYYYMMDD.json` 실행. 날짜 및 JSON/파일을 검사하고 `issues.json`을 신규순으로 갱신한다.
5. 날짜별 JSON, PDF, PNG(요약 `YYYYMMDD.png`, 대표 카드 `YYYYMMDD-cover.png`, 선택 인용 카드 `YYYYMMDD-quote.png`, 선택 TOP3 `YYYYMMDD-top3.png`)와 `issues.json`을 최신 main 기반 단일 commit으로 게시한다. 날짜 중복 금지, 기존 날짜 파일과 공용 프로젝트·비공개 영역 불변. HTML/CSS/JS는 콘텐츠 발행 때마다 수정할 필요 없다. SVG/WebP 등의 상설 프로젝트 커버는 날짜별 자료와 분리한다. manifest는 날짜와 질문만 유지하며, 이미지 파일명을 규칙대로 자동 읽는다.
6. Vercel·GitHub Pages 양쪽에서 최신호, 특정 날짜, PDF/PNG, 아카이브 그리고 각 원문을 확인한다. 비공개 연구 초안 또는 책 기획 내부 메모·개인정보는 공개 데이터에 포함하지 않는다.

JSON 필드: `date`, `question`, `lead`, `items [{regions[],category,status,title,brief,check,fact,action,dateLabel,source,url,support?}]`, `decision`, `coverage?`, `issueNumber?`, `visual?` (`axes [{axis,title,lines[]}]`, `quote`).
