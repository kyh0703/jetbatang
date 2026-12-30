# JetBatang NF

[![Release](https://img.shields.io/github/v/release/kyh0703/jetbatang)](../../releases/latest)
[![Downloads](https://img.shields.io/github/downloads/kyh0703/jetbatang/total)](../../releases)
[![License](https://img.shields.io/badge/license-OFL--1.1-blue)](LICENSE)

JetBrains Mono Nerd Font 에 리디바탕 한글을 합친 터미널용 글꼴이에요.

![JetBatang NF 미리보기](docs/preview.png)

코딩 환경이 IDE 에서 터미널로 옮겨 오고 에이전트에게 작업을 맡기게 되면서, 요즘은 터미널에서 코드보다
텍스트를 읽는 시간이 더 길어졌습니다. 그러다 보니 터미널의 한글이 자꾸 눈에 걸리더라고요.

그래서 리디에서 나온 전자책 전용 폰트인 [리디바탕](https://ridicorp.com/ridibatang/)(RIDIBatang) 과
[JetBrains Mono](https://www.jetbrains.com/lp/mono/) 를 하나로 합쳐 봤습니다. 만들어 놓고 직접 써 보니 무척
만족스러워서, 다른 분들도 쓰시면 좋을 것 같아 공유합니다.

써 보시다가 이상한 부분이 있으면 [Issues](../../issues) 로 알려 주세요. 감사합니다.

## 특징

- 한글 글자폭이 라틴의 정확히 두 배라, 한글을 섞어 써도 터미널 격자가 어긋나지 않아요.
- JetBrains Mono 의 리거처와 Nerd Font 아이콘을 그대로 쓸 수 있어요.
- 굵기 여덟 단계마다 정체와 이탤릭이 있어 모두 열여섯 종이에요.
- 가나와 전각 문자, `※ ① ★ ㈜ ㎡ ℃ ₩` 같은 기호도 들어 있어요.
- macOS 파일 이름처럼 자모가 분리된(NFD) 한글도 완성형과 같은 모양으로 보여요. 앱이 OpenType 조합을 지원해야 해요.

## 미리보기

**굵기**

![굵기 여덟 단계](docs/weights.png)

**크기**

![13px부터 18px까지](docs/sizes.png)

**비교용 예문**

```text
JetBatang NF 테스트 ABC abc 0123456789
가각간갇갈감갑값같꿇뷁힣
한글과 English 가 섞인 주석 한 줄
if (상태 === "완료") return "성공";
ㄱㄴㄷㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ
ひらがな カタカナ コーヒー データ サーバー
（）［］｛｝，．：；！？ ㈜ ㎡ ￦
※ 주의 ① ② ③ ★ ☆ Ⅳ 25℃ ₩1,000
```

## 설치

[Releases](../../releases/latest) 에서 필요한 파일을 받으세요.

| 파일                    | 내용                           |
| ----------------------- | ------------------------------ |
| `JetBatangNF-basic.zip` | Regular·Bold·Italic·BoldItalic |
| `JetBatangNF-all.zip`   | 열여섯 종 전체                 |
| `JetBatangNF-*.ttf`     | 낱개 글꼴                      |

### Windows

`ttf` 를 우클릭하고 **모든 사용자용으로 설치** 를 고르세요. 현재 사용자용으로만 설치하면
[Windows 의 알려진 문제](https://github.com/microsoft/terminal/issues/19707) 때문에 Windows Terminal 이 글꼴을 읽지
못하거나 종료될 수 있어요. WSL 을 Windows Terminal 에서 쓸 때도 Windows 쪽에 설치하세요.

ZIP 에 든 스크립트로도 설치할 수 있어요. 관리자 PowerShell 에서 실행하세요.

```powershell
powershell -ExecutionPolicy Bypass -File install-windows.ps1 -AllUsers    # 설치
powershell -ExecutionPolicy Bypass -File install-windows.ps1              # 업데이트
powershell -ExecutionPolicy Bypass -File install-windows.ps1 -Uninstall   # 제거
```

### macOS

`ttf` 를 `~/Library/Fonts/` 에 넣으세요.

### Linux

`ttf` 를 `~/.local/share/fonts/` 에 넣고 `fc-cache -fv` 를 실행하세요.

## 사용

설치한 뒤 터미널을 완전히 종료했다가 다시 열고, 글꼴 이름을 `JetBatang NF` 로 지정하세요.

굵기마다 가족이 따로 보이는 앱(Windows 의 GDI 방식)에서는 아래 이름을 쓰세요.

| 굵기       | GDI 방식 앱의 가족 이름   | 스타일             |
| ---------- | ------------------------- | ------------------ |
| Thin       | `JetBatang NF Thin`       | Regular / Italic   |
| ExtraLight | `JetBatang NF ExtraLight` | Regular / Italic   |
| Light      | `JetBatang NF Light`      | Regular / Italic   |
| Regular    | `JetBatang NF`            | Regular / Italic   |
| Medium     | `JetBatang NF Medium`     | Regular / Italic   |
| SemiBold   | `JetBatang NF SemiBold`   | Regular / Italic   |
| Bold       | `JetBatang NF`            | Bold / Bold Italic |
| ExtraBold  | `JetBatang NF ExtraBold`  | Regular / Italic   |

## 알려진 한계

- 한자와 옛한글 자모, 가나 `ゝ ゞ ヽ ヾ ゟ ゠ ヿ` 는 없어요.
- 13px 아래에서는 굵은 한글의 속공간이 메워져요.
- 한글에는 힌팅이 없어서, Windows 등에서 작은 크기로 보면 라틴보다 흐릿해요.

## 직접 빌드하기

Python 과 `curl`, `unzip` 이 필요해요. 결과는 `fonts/` 에 만들어져요.

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
VERSION=1.9.1 ./build.sh
python3 -m unittest discover tests
```

일부 굵기만 만들려면 `VERSION=1.9.1 ./build.sh Thin ThinItalic` 처럼 굵기를 지정하세요. 결과는
`build/preview-fonts/` 에 만들어져요. 바꿀 수 있는 빌드 값은 `build.sh` 의 `DEFAULTS` 에, 코드 구성은
`jetbatang/__init__.py` 에 적혀 있어요.

릴리스할 때는 `README.md` 와 `build.sh` 의 예시 버전을 올려 `main` 에 올린 뒤 `VERSION=X.Y.Z ./release.sh` 를 실행하세요.
빌드와 검사를 거쳐 초안 릴리스를 만들어요.

## 사용한 원본 글꼴

| 글꼴                                                                                                                                  | 쓰는 곳                          |
| ------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| [JetBrainsMono Nerd Font Mono](https://github.com/ryanoasis/nerd-fonts)                                                               | 라틴, 기호, 아이콘               |
| [RIDIBatang](https://ridicorp.com/ridibatang/) ([원본 파일](https://ridicorp.com/wp-content/themes/ridicorp/css/font/RIDIBatang.otf)) | 한글, 가나, 전각 문자, 일부 기호 |

## 라이선스

[SIL Open Font License 1.1](LICENSE) 을 따라요. 아이콘은 묶음마다 원래 라이선스를 따라요. 저작권 표시와 아이콘 묶음별
라이선스·출처는 [LICENSE](LICENSE) 에 있어요.
