# 그림자 경계 | Shadow Boundary

현실과 그림자 세계를 오가며 발판을 찾아 올라가고, 상자로 스위치를 눌러 상단 출구로 탈출하는 2D 퍼즐 플랫폼 게임입니다.

## 게임 실행

- 브라우저 버전: [shadow_boundary_game.html](./Submissions/ShadowBoundary/shadow_boundary_game.html)을 브라우저에서 엽니다.
- Pico2D 버전: Pico2D가 설치된 환경에서 저장소 루트 기준으로 실행합니다.

```powershell
python Submissions\ShadowBoundary\shadow_boundary_demo.py
```

조작: 방향키 또는 A/D 이동, Space 또는 위쪽 방향키 점프, Z 세계 전환, E 상자 밀기, R 재시작.

## 코드와 테스트

- [Pico2D 게임 소스](./Submissions/ShadowBoundary/shadow_boundary_demo.py)
- [브라우저 게임 소스](./Submissions/ShadowBoundary/shadow_boundary_game.html)
- [게임 테스트](./Submissions/ShadowBoundary/test_shadow_boundary.py)
- [개발 진행 및 실행 안내](./Submissions/ShadowBoundary/README_Second_Presentation.txt)

테스트 실행:

```powershell
python -m unittest discover -s Submissions/ShadowBoundary -p "test_*.py"
```

## 발표 제출물과 Git 통계

- [Git 통계 생성 스크립트](./audit.py)
- [Git 통계 보고서](./git-audit-report.html)
- [3차 발표 PowerPoint](./Submissions/ShadowBoundary/Shadow_Boundary_Third_Presentation.pptx)
- [3차 발표 대본](./Submissions/ShadowBoundary/Shadow_Boundary_Third_Presentation_Script.txt)
- [제출 ZIP](./Submissions/ShadowBoundary/Shadow_Boundary_3rd_Submission.zip)

## 커밋 기록

[저장소 전체 커밋 기록](https://github.com/fdkdssagdaf/2DGP-2024180040/commits/main) ·
[게임 소스 커밋 기록](https://github.com/fdkdssagdaf/2DGP-2024180040/commits/main/Submissions/ShadowBoundary/shadow_boundary_demo.py)
