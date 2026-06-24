# AI Documentary Pipeline

이 저장소의 목표는 AI를 "최종 감독"이 아니라 "러프컷 편집자"로 쓰는 것입니다.
사람은 주제, 팩트, 저작권, 최종 리듬을 잡고, AI와 스크립트는 반복 작업을 맡습니다.

## Pipeline

1. `brief.md`에서 영상의 질문과 결론을 정합니다.
2. `sources.md`에 논문, 기관 자료, 기사, 이미지 출처 후보를 정리합니다.
3. `script.md`에 내레이션 원고를 씁니다.
4. `shotlist.json`에 장면별 목적, 필요한 자료, 검색어를 적습니다.
5. `assets.csv`에 실제 사용할 이미지/영상/음원 파일과 라이선스를 기록합니다.
6. `edit_plan.json`에 타임라인, 컷 길이, 모션, 자막, SFX를 지정합니다.
7. `scripts/build_rough_cut.py`로 자동 러프컷을 만듭니다.
8. DaVinci Resolve나 Premiere에서 사람이 최종 컷, 색, 사운드, 썸네일을 다듬습니다.

## What AI Can Own

- 자료 검색 키워드 생성
- 컷별 이미지/영상 후보 수집
- 출처와 라이선스 표 초안 작성
- 장면별 자막과 화면 문구 생성
- `edit_plan.json` 초안 생성
- placeholder 기반 러프컷 조립
- Manim 컷 렌더 명령 추천

## Human Review Gates

- 주장과 수치가 원 출처와 맞는지 확인합니다.
- 이미지/영상 라이선스가 상업적 유튜브 사용에 맞는지 확인합니다.
- AI 생성 이미지가 사실 자료처럼 오해되지 않는지 확인합니다.
- YouTube 업로드 시 현실적인 AI/합성 콘텐츠 공개가 필요한지 판단합니다.
- 최종 영상의 초반 30초 후킹과 2분 단위 리듬을 직접 봅니다.

## File Contracts

`shotlist.json`은 스토리 설계 파일입니다. 장면의 의도, 필요한 자료, 검색어를 담습니다.

`edit_plan.json`은 편집 실행 파일입니다. 각 clip은 다음 필드를 가져야 합니다.

```json
{
  "id": "c001",
  "duration": 20,
  "visual": "title_card",
  "source": {"type": "placeholder", "query": "quantum mechanics linear algebra"},
  "motion": "slow_push",
  "caption": "양자역학은 벡터의 언어입니다.",
  "narration": "오늘의 핵심은 세 문장입니다.",
  "sfx": "soft_hit"
}
```

`assets.csv`는 권리 관리 파일입니다. 실제 자산이 들어올 때마다 source URL, license,
credit을 비워두지 않습니다.
