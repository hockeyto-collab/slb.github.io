# 검색 노출 설정과 운영

확인일: 2026-12-01. 이 문서는 사이트 관리용이며 홈페이지의 사용자 메뉴에는 표시하지 않습니다.

## 적용 범위

- 공개 주요 8페이지의 고유 제목·설명, 작성자, 대표주소, 공유 정보와 JSON-LD를 관리합니다.
- 홈의 Person·Organization·WebSite는 공개된 최학희 소개와 공식 블로그·유튜브만 연결합니다. 주소·평점·수상·설립연도 등 확인되지 않은 정보는 추가하지 않습니다.
- 하위 페이지는 실제 메뉴 구조에 맞는 WebPage/CollectionPage/ContactPage와 BreadcrumbList를 사용합니다. 구조화 데이터는 사용자에게 보이는 내용과 일치해야 합니다.
- 사이트맵: https://hockeyto-collab.github.io/slb.github.io/sitemap.xml
- index.html의 대표주소는 디렉터리 주소입니다. about.html 리디렉션과 메뉴 밖의 중복 서비스 소개 페이지, 검토·개발 파일은 사이트맵에 넣지 않습니다.
- sitemap.xml의 lastmod는 해당 페이지를 실제 수정한 날짜로 갱신합니다. 이번 8페이지는 2026-12-01에 제목·설명·구조화 정보를 수정했습니다. 단순히 사이트맵을 다시 만든 날짜로 일괄 갱신하지 않습니다.

## Google Search Console

1. https://search.google.com/search-console 에서 소유자 Google 계정으로 로그인합니다.
2. URL 접두어 속성으로 https://hockeyto-collab.github.io/slb.github.io/ 를 추가합니다. github.io 전체 도메인의 DNS 소유권을 요구하는 도메인 속성을 선택하지 않습니다.
3. HTML 태그 방식의 실제 google-site-verification 값을 index.html의 head에 넣고 배포한 뒤 확인합니다. 발급받지 않은 확인 코드를 만들어 넣지 않습니다.
4. Sitemaps에서 위 사이트맵 주소를 제출합니다. URL 검사에서 홈과 주요 서비스 페이지의 실제 색인 가능 여부를 검사하고 필요한 경우 색인 생성을 요청합니다.
5. 실적 화면에서 최학희·시니어라이프비즈니스·시니어트렌드·시니어비즈니스 및 교육/강연/컨설팅 조합의 노출·클릭을 확인합니다.

## 네이버 서치어드바이저

- https://searchadvisor.naver.com/ 의 사이트 등록은 호스트 단위입니다. 현재 /slb.github.io/ 경로를 독립 호스트처럼 등록했다고 보고하지 않습니다.
- 현재 호스트 루트 https://hockeyto-collab.github.io/ 는 404입니다. 계정의 루트 GitHub Pages 저장소와 공개 루트 페이지를 마련하면 그곳에 실제 naver-site-verification 태그 또는 확인 HTML 파일을 배포해 소유확인을 진행할 수 있습니다. 도메인 구매가 필수인 것은 아닙니다.
- 소유확인 후 현재 프로젝트의 사이트맵을 제출하고 웹페이지 수집과 노출 상태를 확인합니다. 소유확인 전에도 공개 웹페이지가 자동 수집될 수 있습니다.

## robots.txt와 AI 검색

- 실제 로봇 규칙 위치는 https://hockeyto-collab.github.io/robots.txt 입니다. 확인 시 404였으며 차단 규칙은 발견되지 않았습니다.
- 프로젝트 경로 /slb.github.io/robots.txt에 파일만 추가해 검색로봇을 허용했다고 보고하지 않습니다. robots.txt가 없는 것 자체는 검색 차단을 뜻하지 않습니다.
- OAI-SearchBot은 ChatGPT 검색용, GPTBot은 학습용으로 별개입니다. 검색 노출을 위해 학습 설정까지 바꾸지 않습니다.
- Google AI 검색에도 기본 SEO와 실제 텍스트·내부 링크·정확한 내용이 중요합니다. llms.txt나 특별한 AI 스키마가 필수라고 안내하지 않습니다.

## IndexNow 변경 알림

- indexnow-config.json은 호스트·키 파일 위치·공개 URL 목록을 관리합니다. 키 파일은 프로토콜의 공개 소유확인 파일이며 계정 비밀번호가 아닙니다.
- 변경한 페이지를 실제 배포하고 키 파일이 정상 제공되는 것을 확인한 다음 https://api.indexnow.org/indexnow 로 JSON POST합니다. key는 keyLocation의 파일 내용으로 읽습니다.
- 현재 사이트는 하위 경로이므로 keyLocation을 반드시 포함하고, 해당 경로 아래의 canonical URL만 보냅니다.
- 한 참여 엔진으로 보낸 알림은 네이버·빙 등 참여 검색엔진에 공유됩니다. Google Search Console의 등록·사이트맵 제출을 대신하지 않습니다.
- 200은 제출 접수, 202는 키 검증 대기입니다. 검색 수집·색인·노출·순위 완료로 해석하지 않습니다. 실제로 변경하지 않은 URL을 반복 전송하지 않습니다.

## 외부 채널

블로그 프로필·유튜브 채널 소개·공개 저자 소개에 공식 홈페이지 https://hockeyto-collab.github.io/slb.github.io/ 를 연결하고, 이름과 사업체 표기를 일관되게 사용합니다. 연구와 사례를 웹에서 읽을 수 있는 텍스트로 계속 축적합니다. 검색 결과·AI 답변 포함과 순위는 각 서비스가 결정하며 보장하지 않습니다.
