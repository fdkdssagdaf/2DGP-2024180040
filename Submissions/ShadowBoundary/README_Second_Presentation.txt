그림자 경계 3차 발표 준비 파일

발표자료
- Shadow_Boundary_Third_Presentation.pptx: 녹화용 PowerPoint (표지 + 필수 3페이지)
- Shadow_Boundary_Third_Presentation.html: 목차 및 필수 3개 발표 페이지 미리보기
- Shadow_Boundary_Third_Presentation_Script.txt: 90초 발표 대본
- build_third_presentation.py: 같은 내용을 PowerPoint 파일로 생성하는 스크립트
- git-audit-report.html: 시작일·개발 기간·커밋 수·일별 그래프 보고서

게임 데모
- shadow_boundary_demo.py: 그림자 경계 플레이 데모
- shadow_boundary_game.html: Python 설치 없이 브라우저에서 바로 플레이하는 버전
- run_shadow_boundary_demo.bat: Windows 실행 파일

실행 방법
브라우저 버전은 shadow_boundary_game.html을 브라우저에서 엽니다.
Python 버전은 프로젝트 저장소 루트에서 실행:
python Submissions\ShadowBoundary\shadow_boundary_demo.py
두 게임 모두 상단 출구로 향하는 발판 경로가 세계별로 나뉘어 있어,
Z 키로 현실과 그림자 세계를 번갈아 바꿔야 합니다.
게임 화면 안에는 설명 문구가 없으며, 조작법은 이 안내의 조작 항목을 참고합니다.

Git 통계 보고서 생성
프로젝트 저장소 루트에서 실행:
python audit.py

audit.py는 HEAD 이력을 집계하며, 로컬 HEAD가 없을 때는 origin/main을 사용합니다.
제출된 HTML 보고서와 발표 통계는 2026-12-01 기준 origin/main의 스냅샷으로,
이번 발표자료를 저장소에 반영하는 커밋은 포함하지 않습니다.
관찰 기간은 첫 커밋일부터 실행일까지이며, 커밋이 없는 날짜도 그래프에 표시됩니다.
보고서를 PDF로 보관하려면 열린 브라우저에서 인쇄를 선택한 뒤 PDF로 저장합니다.

PowerPoint 파일 생성
프로젝트 저장소 루트에서 실행:
python Submissions\ShadowBoundary\build_third_presentation.py

조작
- 방향키 또는 A/D: 이동
- Space 또는 위쪽 방향키: 점프
- Z: 현실과 그림자 세계 전환
- E: 상자 밀기
- R: 현재 스테이지 다시 시작
- 클리어 후 Enter: 다음 스테이지 진행
- ESC: 종료

테스트
프로젝트 저장소 루트에서 실행:
python -m unittest discover -s Submissions\ShadowBoundary -p test_*.py

발표 가이드 준비
- 1분 30초 영상에 게임 소개, Git 개발 통계, 실제 게임 시연을 모두 포함합니다.
- 글자·통계 수치가 선명하고 음성이 명확한지 영상을 직접 재생해 확인합니다.
- 영상은 YouTube에 업로드하고 링크를 e-class에 제출합니다.
- 프로젝트 저장소 링크를 e-class에 제출하고 git-audit-report.html 및 3차 발표자료를 저장소에 포함합니다.
- 제출 기한은 발표 당일 오전 11시 59분입니다.

게임 플레이 영상 녹화 및 YouTube 업로드는 별도로 완료해야 합니다. 현재 PPT의 시연 페이지는 영상 삽입을 위한 준비 페이지입니다.
