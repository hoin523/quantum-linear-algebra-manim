# Quantum Linear Algebra Manim

Manim으로 수학과 과학 원리를 설명하는 유튜브 영상 제작용 저장소입니다. 첫 영상은
`양자역학을 선형대수로 직관화하기`입니다.

이 저장소는 영상별로 독립 폴더를 두고, 각 폴더에 Manim scene, 내레이션 원고,
제작 메모를 함께 보관합니다. 유튜브에 업로드한 뒤에는 아래 표와
`videos/video_index.json`의 `youtube_url`만 채우면 됩니다.

## Video Index

| ID | 제목 | 폴더 | YouTube |
| --- | --- | --- | --- |
| 001 | 양자역학을 선형대수로 직관화하기 | [videos/001_quantum_linear_algebra](videos/001_quantum_linear_algebra) | 준비 중 |

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[render,dev]"
make test
make render-low
```

`render-low`는 빠른 미리보기용입니다. 최종 렌더는 다음 명령을 사용합니다.

```bash
make render-high
```

LaTeX가 설치되어 있지 않아도 렌더할 수 있도록, 첫 영상은 Manim `Text` 기반으로
작성했습니다.

## Repository Layout

```text
src/qm_viz/                         공통 수학 헬퍼
videos/video_index.json             영상별 메타데이터와 유튜브 링크 슬롯
videos/001_quantum_linear_algebra/  1편 Manim scene, 원고, 제작 메모
docs/channel_style.md               채널 톤과 제작 원칙
docs/ai_documentary_pipeline.md     AI 러프컷 제작 파이프라인
scripts/render_episode.py           영상 ID로 렌더링하는 작은 CLI
scripts/build_rough_cut.py          edit_plan.json 기반 자동 러프컷 빌더
tests/                              수학 헬퍼와 영상 구조 테스트
```

## Episode Workflow

1. `videos/video_index.json`에 새 에피소드를 추가합니다.
2. `videos/<id>_<slug>/README.md`, `script.md`, `scene.py`를 만듭니다.
3. `python -m unittest discover -s tests`로 구조를 확인합니다.
4. `python scripts/render_episode.py <id> --quality low`로 미리보기 렌더를 확인합니다.
5. 유튜브 업로드 후 README 표와 `video_index.json`의 링크를 업데이트합니다.

## AI Rough Cut

10분형 다큐 편집은 `edit_plan.json`을 기준으로 자동 조립합니다. 아직 이미지나
스톡 영상이 없으면 placeholder 카드로 대체하므로, 원고 단계에서도 전체 호흡을
먼저 확인할 수 있습니다.

```bash
python scripts/build_rough_cut.py 001 --dry-run
python scripts/build_rough_cut.py 001 --max-duration 20 --output exports/001_smoke.mp4
python scripts/build_rough_cut.py 001 --output exports/001_rough_cut.mp4
```

`--max-duration`은 빠른 검수용입니다. 실제 10분 컷은 옵션 없이 실행합니다.
