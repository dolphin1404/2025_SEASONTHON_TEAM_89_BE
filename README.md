# 위허메, 금융범죄를 예방하는 가장 똑똑한 키보드
<img width="1347" height="298" alt="Slice 1 (3)" src="https://github.com/user-attachments/assets/e7c967dc-a039-4173-8627-7f4d573041fe" />

<p align="center">
    <img height="387" alt="Group 1597880445" src="https://github.com/user-attachments/assets/6dc9d80b-a9ba-474a-8ffc-d3c030386382" />
</p>
위 급한 판단 실수의 순간!<br />
허 위 정보에 흔들리지 않도록!<br />
메 시지를 감지해! 금융범죄를 예방하는 키보드 기반 서비스<br />

## 시스템 아키텍쳐
<p align="center">
    <img width="1122" alt="Slice 2" src="./images/system_architecture.png" />
</p>

## ERD
<p align="center">
    <img width="1122" alt="Slice 2" src="./images/erd.png" />
</p>

## config 가이드

./app/config.py 파일을 생성 후 sample_config.py 파일을 참고하여 아래 코드와 같이 작성합니다.

```py
from app.sample_config import Config

class Development(Config):
    WEB_HOST = '0.0.0.0'
    WEB_PORT = 서버 포트 번호

    # Ollama
    OLLAMA_URL = 'OLLAMA 서버 주소'
    OLLAMA_MODEL = 'fraud-detector:latest'

    # Push Alarm
    AUTH_KEY_PATH = '.p8 파일 경로'
    TEAM_ID = 'Apple Developer Team ID'
    AUTH_KEY_ID = '.p8 인증 키 ID'
    APP_BUNDLE_ID = '앱의 Bundle ID'
    IS_PRODUCTION = True | False # 프로덕션 환경 여부
```

.env 파일을 생성 후 아래 코드와 같이 작성합니다.

```py
    # Kakao Login Settings
    kakao_token_url=https://kauth.kakao.com/oauth/token
    kakao_auth_url=https://kauth.kakao.com/oauth/authorize
    kakao_userInfo_url=https://kapi.kakao.com/v2/user/me
    kakao_client_url=your_kakao_client_url
    redirect_url=your_redirect_url

    # 새로운 설정들 (호환성)
    KAKAO_CLIENT_ID=your_kakao_client_url
    KAKAO_REDIRECT_URI=your_redirect_url
    KAKAO_ADMIN_KEY=your_kakao_admin_key

    # 프로젝트
    PROJECT_NAME=WatchOut
    APP_BUNDLE_ID=com.jaesuneo.WatchOut
    APP_CUSTOM_SCHEME=watchout

    # MySQL DB
    MYSQL_HOST=127.0.0.1
    MYSQL_PORT=3306
    MYSQL_DATABASE=your_db
    MYSQL_USERNAME=your_username
    MYSQL_PASSWORD=your_pw

    # Legacy MySQL 세팅 (config.py에서 사용)
    MYSQL_SERVER=127.0.0.1
    MYSQL_USER=your_db
    MYSQL_PASSWORD=your_username
    MYSQL_DB=your_pw

    # JWT 세팅
    JWT_SECRET_KEY=your_jwt_secret_key
    JWT_ALGORITHM=HS256
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES=43200 

    # 서버 설정
    SERVER_HOST=0.0.0.0
    SERVER_PORT=8000
    ENVIRONMENT=production

    # 로깅 설정
    LOG_LEVEL=INFO
    SQL_ECHO=false

    # ML 라벨링 CSV 저장 디렉터리 (없으면 <repo>/data/ml_inbox)
    # POST /api/ml/labeled-csv 로 수신한 라벨링 CSV(원시 바이트, BOM 보존)가 여기에 쌓인다.
    # ml/phishing-classifier 학습 파이프라인의 import_csv.py 가 data/inbox/*.csv 를 glob 하므로,
    # 운영 시 이 값을 그 inbox 로 지정하거나 해당 디렉터리로 rsync 한다.
    ML_INBOX_DIR=/srv/ml/phishing-classifier/data/inbox

    # 온디바이스 모델 정적 서빙 디렉터리 (없으면 <repo>/model)
    # /model/<filename> 경로로 이 디렉터리의 파일을 그대로 서빙한다. 시작 시 자동 생성.
    # 운영 시 서버의 실제 배포 경로(예: /model)로 지정하고 그곳에 scp 로 모델을 올린다.
    MODEL_DIR=/model
```

## Ollama 및 Gemma 3:4B 설치 가이드

### 1. Ollama 설치

**Windows:**
```bash
# 1. Ollama 공식 사이트에서 Windows 설치 파일 다운로드
# https://ollama.ai/download/windows

# 2. 다운로드한 .exe 파일 실행하여 설치

# 3. 설치 완료 후 명령 프롬프트/PowerShell에서 확인
ollama --version
```

**macOS:**
```bash
# 1. Homebrew를 사용한 설치
brew install ollama

# 2. 또는 공식 사이트에서 .dmg 파일 다운로드
# https://ollama.ai/download/mac
```


### 2. Gemma3 4B 모델 설치

```bash
# Ollama 서비스 시작
ollama serve

# 새 터미널에서 Gemma 3 4B 모델 다운로드 및 설치
ollama pull gemma3:4b

# 설치 확인
ollama list

# 모델에 System prompt 통합
ollama create fraud-detector -f ./Modelfile
```


## 모델 파일 배포 (온디바이스 SLLM)

안드로이드 앱은 온디바이스 LLM 번들을 서버에서 정적으로 내려받는다. 서버는 `MODEL_DIR`
디렉터리를 `/model` 경로에 그대로 서빙하며, 운영자는 SSH(scp)로 이 디렉터리에 직접 파일을 올린다.

### 서빙 URL 형식

```
https://wiheome.ajb.kr/model/<filename>
```

예) `MODEL_DIR/hyperclovax-seed-0.5b-it-int4.task` →
`https://wiheome.ajb.kr/model/hyperclovax-seed-0.5b-it-int4.task`

### MODEL_DIR 설정

- 환경변수 `MODEL_DIR` 로 서빙 디렉터리를 지정한다 (예: `MODEL_DIR=/model`).
- 지정하지 않으면 리포 루트의 `<repo>/model` 을 사용한다.
- 앱 시작 시 `os.makedirs(..., exist_ok=True)` 로 자동 생성하므로, 비어 있거나
  아직 없어도 서버는 크래시하지 않는다.

### scp 업로드 예시

```sh
# 로컬의 모델 번들을 서버 배포 디렉터리(/model)로 업로드
scp ./hyperclovax-seed-0.5b-it-int4.task \
    user@wiheome.ajb.kr:/model/

# 업로드 후 무결성 확인 (서버에서)
sha256sum /model/hyperclovax-seed-0.5b-it-int4.task
```

### 현재 배포 파일

| 파일명 | 크기(bytes) | SHA-256 |
| --- | --- | --- |
| `hyperclovax-seed-0.5b-it-int4.task` | 302,769,416 | `a532af447602fd40a4c5938f4d09e5797321c00e48a3d352e88ff6e0a4d1dfc4` |

### 라이선스 고지

HyperCLOVA X SEED 파생 모델을 배포하는 경우, 라이선스 고지
( https://huggingface.co/naver-hyperclovax/HyperCLOVAX-SEED-Text-Instruct-0.5B )
사본을 `MODEL_DIR` 에 함께 둘 것. (`model/NOTICE` 참고)

### HTTP Range(부분 다운로드) 관련 주의

현재 설치된 `starlette 0.27.0` 의 `StaticFiles`(`FileResponse`)는 HTTP `Range` 요청을
지원하지 않는다 — `Range` 헤더를 무시하고 항상 `200` 으로 전체 파일을 스트리밍한다.
따라서 앱이 `.part` 로 이어받기(206 Partial Content)를 시도해도 서버는 처음부터 다시 보낸다.
**전체 다운로드는 정상 동작**하며, 이어받기가 필요하면 `starlette>=0.36` 으로 업그레이드해야 한다.

## 실행법

```sh
python -m app
```

