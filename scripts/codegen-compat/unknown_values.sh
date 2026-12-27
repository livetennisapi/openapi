#!/usr/bin/env bash
# Do clients generated from this spec accept a value their enum does not list?
#
#   scripts/codegen-compat/unknown_values.sh WORK_DIR [CSV_OUT]
#
# Compatibility within v1 lets an open vocabulary gain values, and asks clients to read an
# unknown one as "other". This checks what each generator of run.sh makes of that. It uses the
# same pinned generators and the same smoke call (GET /fixtures against mock_server.py), with
# four specs and three responses written by unknown_values_prep.py:
#   S      the published spec              Snn    S with Fixture.round_code non-nullable
#   Splus  S with the value R256 added     Sopen  S with the open enums as plain values
#   base   the recorded page               known  rows with round_code QF (listed)
#   unknown  rows with round_code R256, a value S does not list
# A third run of S uses openapi-generator's enumUnknownDefaultCase option.
#
# No docker: the toolchains (JDK 21, Maven, Go, .NET 10, the generator jar) are downloaded once
# into TOOLS (default WORK_DIR/tools). Needs curl, python3, node and npm. No API key is used.
set -uo pipefail

H="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$H/../.." && pwd)"
W="${1:?usage: unknown_values.sh WORK_DIR [CSV_OUT]}"
mkdir -p "$W"
W="$(cd "$W" && pwd)"
CSV="${2:-$W/codegen-unknown-values.csv}"
T="${TOOLS:-$W/tools}"
mkdir -p "$T"
LOG="$W/run.log"; : > "$LOG"
TOOLCHAIN="${CSV%.csv}.toolchain.txt"
echo "run_date,spec,response,generator,target,generate,build,smoke,notes,spec_version" > "$CSV"
RUN_DATE="$(date -u +%Y-%m-%d)"
SPEC_VERSION="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["info"]["version"])' "$REPO/docs/openapi.json")"

OAG_VERSION=7.27.0; OAPI_CODEGEN=v2.8.2; OPENAPI_TS=7.13.0; OPENAPI_FETCH=0.17.0; TYPESCRIPT=5.9.3
GO_VERSION=1.27.3; MAVEN_VERSION=3.9.9

fetch() { curl -fsSL --retry 3 --retry-delay 5 -o "$2" "$1"; }
need() { "$@" >> "$LOG" 2>&1 || { echo "setup failed: $*" | tee -a "$LOG"; tail -20 "$LOG"; exit 1; }; }

# --- toolchains, kept in TOOLS between runs ------------------------------------
if [ ! -x "$T/jdk/bin/java" ]; then
  need fetch "https://api.adoptium.net/v3/binary/latest/21/ga/linux/x64/jdk/hotspot/normal/eclipse" "$T/jdk.tgz"
  mkdir -p "$T/jdk" && need tar -xzf "$T/jdk.tgz" -C "$T/jdk" --strip-components=1 && rm -f "$T/jdk.tgz"
fi
if [ ! -x "$T/maven/bin/mvn" ]; then
  need fetch "https://archive.apache.org/dist/maven/maven-3/$MAVEN_VERSION/binaries/apache-maven-$MAVEN_VERSION-bin.tar.gz" "$T/mvn.tgz"
  mkdir -p "$T/maven" && need tar -xzf "$T/mvn.tgz" -C "$T/maven" --strip-components=1 && rm -f "$T/mvn.tgz"
fi
if [ ! -f "$T/oag-$OAG_VERSION.jar" ]; then
  need fetch "https://repo1.maven.org/maven2/org/openapitools/openapi-generator-cli/$OAG_VERSION/openapi-generator-cli-$OAG_VERSION.jar" "$T/oag-$OAG_VERSION.jar"
fi
if [ ! -x "$T/go/bin/go" ]; then
  need fetch "https://go.dev/dl/go$GO_VERSION.linux-amd64.tar.gz" "$T/go.tgz"
  need tar -xzf "$T/go.tgz" -C "$T" && rm -f "$T/go.tgz"
fi
if [ ! -x "$T/dotnet/dotnet" ]; then
  need fetch "https://dot.net/v1/dotnet-install.sh" "$T/dotnet-install.sh"
  need bash "$T/dotnet-install.sh" --channel 10.0 --install-dir "$T/dotnet" --no-path
fi
export JAVA_HOME="$T/jdk" GOPATH="$T/gopath" GOMODCACHE="$T/gomod" GOCACHE="$T/gocache" GOTOOLCHAIN=local
export DOTNET_ROOT="$T/dotnet" DOTNET_CLI_HOME="$T/dotnethome" NUGET_PACKAGES="$T/nuget"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export PATH="$T/jdk/bin:$T/maven/bin:$T/go/bin:$T/dotnet:$T/bin:$PATH"
mkdir -p "$T/tsenv"
[ -f "$T/tsenv/package.json" ] || need sh -c "cd '$T/tsenv' && npm init -y"
need sh -c "cd '$T/tsenv' && npm install --no-audit --no-fund typescript@$TYPESCRIPT openapi-typescript@$OPENAPI_TS openapi-fetch@$OPENAPI_FETCH @types/node@22"
TSC="$T/tsenv/node_modules/.bin/tsc"
[ -x "$T/bin/oapi-codegen" ] || need env GOBIN="$T/bin" go install "github.com/oapi-codegen/oapi-codegen/v2/cmd/oapi-codegen@$OAPI_CODEGEN"

{
  echo "run_date: $(date -u +%Y-%m-%d)"
  echo "host cpus: $(nproc)"
  echo "python: $(python3 --version 2>&1 | awk '{print $2}')"
  echo "node: $(node --version)"
  echo "tsc: $("$TSC" --version | awk '{print $2}')"
  echo "go: $(go version | awk '{print $3}')"
  echo "java: $(java -version 2>&1 | head -1)"
  echo "maven: $(mvn -v 2>/dev/null | head -1)"
  echo "dotnet: $(dotnet --version)"
  echo "openapi-generator: $(java -jar "$T/oag-$OAG_VERSION.jar" version 2>/dev/null | tail -1)"
  echo "openapi-typescript: $OPENAPI_TS, openapi-fetch: $OPENAPI_FETCH, oapi-codegen: $OAPI_CODEGEN"
  echo "spec: docs/openapi.json, info.version $SPEC_VERSION"
} > "$TOOLCHAIN"
cat "$TOOLCHAIN"

python3 -I "$H/unknown_values_prep.py" "$REPO/docs/openapi.json" "$H/fixtures.json" "$H/smoke/Smoke.java" "$W" | tee -a "$LOG"

# --- mocks ------------------------------------------------------------------------
declare -A PORT=([base]=18765 [known]=18766 [unknown]=18767)
for r in base known unknown; do
  python3 -I "$H/mock_server.py" "${PORT[$r]}" "$W/resp-$r.json" 2>> "$LOG" &
done
trap 'kill $(jobs -p) 2>/dev/null' EXIT
sleep 1

ok() { if "$@" >> "$LOG" 2>&1; then echo pass; else echo fail; fi; }
# smoke SPEC RESP GEN TARGET G B CMD...: run one smoke call and write its row with the error's first line.
smoke() {
  local spec="$1" resp="$2" gen="$3" target="$4" g="$5" b="$6"; shift 6
  local base="http://127.0.0.1:${PORT[$resp]}/api/public/v1" s note=""
  if [ "$g" != pass ] || [ "$b" != pass ]; then
    s=skipped; note="not built"
  else
    local tmp; tmp="$(mktemp)"
    if timeout 300 "$@" "$base" > "$tmp" 2>&1; then s=pass; else
      s=fail
      note="$(grep -m1 -iE 'error|exception|invalid|must be|not one of|cannot|unexpected|panic' "$tmp" | tr -d '"\r' | cut -c1-230)"
      [ -n "$note" ] || note="$(tail -1 "$tmp" | tr -d '"\r' | cut -c1-230)"
    fi
    { echo "== $spec $resp $gen $target"; cat "$tmp"; } >> "$LOG"; rm -f "$tmp"
  fi
  echo "$RUN_DATE,$spec,$resp,$gen,$target,$g,$b,$s,\"$note\",$SPEC_VERSION" >> "$CSV"
  echo "== $spec / $resp / $gen $target: generate=$g build=$b smoke=$s ${note:+[$note]}"
}

oag() { local spec="$1" target="$2" out="$3"; shift 3; rm -rf "$out"
  timeout 900 java -jar "$T/oag-$OAG_VERSION.jar" generate -i "$spec" -g "$target" -o "$out" "$@" ${OAG_EXTRA:-}; }

# build_and_smoke LABEL SPEC RESPONSE...: generate and build every target from spec-SPEC.json
# once, then make the smoke call against each response. LABEL names the rows and the folder.
# With OAG_ONLY set, only the openapi-generator targets run.
build_and_smoke() {
  local V="$1" SPEC="$W/spec-$2.json"; shift 2; local responses=("$@")
  local D="$W/$V"
  mkdir -p "$D"

  # python
  local g b
  g=$(ok oag "$SPEC" python "$D/out-python" --additional-properties=packageName=livetennisapi_gen)
  rm -rf "$D/venv-py"
  b=$(ok sh -c "python3 -m venv '$D/venv-py' && '$D/venv-py/bin/pip' install -q '$D/out-python' && '$D/venv-py/bin/python' -c 'import livetennisapi_gen'")
  for r in "${responses[@]}"; do smoke "$V" "$r" openapi-generator python "$g" "$b" "$D/venv-py/bin/python" -I "$H/smoke/smoke_python.py"; done

  # typescript-fetch
  g=$(ok oag "$SPEC" typescript-fetch "$D/out-ts-fetch")
  rm -rf "$D/ts-fetch" && mkdir -p "$D/ts-fetch" && cp -r "$D/out-ts-fetch" "$D/ts-fetch/gen" 2>/dev/null
  cp "$H/smoke/smoke_typescript_fetch.ts" "$D/ts-fetch/smoke.ts"
  cat > "$D/ts-fetch/tsconfig.json" <<EOF2
{ "compilerOptions": { "target": "es2022", "module": "commonjs", "lib": ["es2022", "dom"], "strict": true,
  "outDir": "dist", "types": ["node"], "typeRoots": ["$T/tsenv/node_modules/@types"] }, "files": ["smoke.ts"] }
EOF2
  b=$(ok "$TSC" -p "$D/ts-fetch")
  for r in "${responses[@]}"; do smoke "$V" "$r" openapi-generator typescript-fetch "$g" "$b" node "$D/ts-fetch/dist/smoke.js"; done

  # go, with the harness fix
  g=$(ok oag "$SPEC" go "$D/out-go" --git-user-id livetennisapi --git-repo-id gen-go --additional-properties=packageName=ltapi \
      --name-mappings has_analysis=HasAnalysisFlag,has_market=HasMarketFlag)
  b=$(ok sh -c "cd '$D/out-go' && go mod tidy && go build ./... && go vet .")
  rm -rf "$D/go-smoke" && mkdir -p "$D/go-smoke" && cp "$H/smoke/go-openapi-generator/main.go" "$D/go-smoke/"
  if [ "$b" = pass ]; then
    b=$(ok sh -c "cd '$D/go-smoke' && go mod init smoke && go mod edit -require github.com/livetennisapi/gen-go@v0.0.0 \
        -replace github.com/livetennisapi/gen-go=../out-go && go mod tidy && go build -o smoke .")
  fi
  for r in "${responses[@]}"; do smoke "$V" "$r" openapi-generator go "$g" "$b" "$D/go-smoke/smoke"; done

  # java (okhttp-gson)
  g=$(ok oag "$SPEC" java "$D/out-java")
  b=$(ok sh -c "cd '$D/out-java' && MAVEN_OPTS=-Xmx1g mvn -B -q -Dmaven.repo.local='$T/m2' -DskipTests -Dmaven.javadoc.skip=true package dependency:copy-dependencies")
  rm -rf "$D/java-smoke" && mkdir -p "$D/java-smoke" && cp "$W/Smoke.java" "$D/java-smoke/"
  local CP
  CP="$(ls "$D"/out-java/target/openapi-java-client-*[0-9].jar 2>/dev/null | head -1):$D/out-java/target/dependency/*"
  if [ "$b" = pass ]; then b=$(ok sh -c "cd '$D/java-smoke' && javac -cp '$CP' -d . Smoke.java"); fi
  for r in "${responses[@]}"; do smoke "$V" "$r" openapi-generator java "$g" "$b" java -cp "$D/java-smoke:$CP" Smoke; done

  # csharp (generichost), with the harness fix
  g=$(ok oag "$SPEC" csharp "$D/out-csharp" --additional-properties=packageName=livetennisapi_gen --model-name-mappings Match=MatchModel)
  b=$(ok dotnet build -nologo -v q "$D/out-csharp/src/livetennisapi_gen/livetennisapi_gen.csproj")
  rm -rf "$D/cs-smoke" && mkdir -p "$D/cs-smoke" && cp "$H/smoke/csharp/"* "$D/cs-smoke/"
  if [ "$b" = pass ]; then b=$(ok dotnet build -nologo -v q "$D/cs-smoke/Smoke.csproj"); fi
  for r in "${responses[@]}"; do smoke "$V" "$r" openapi-generator csharp "$g" "$b" dotnet run --no-build -v q --project "$D/cs-smoke/Smoke.csproj"; done

  [ -n "${OAG_ONLY:-}" ] && return 0

  # openapi-typescript + openapi-fetch
  rm -rf "$D/ots" && mkdir -p "$D/ots"
  g=$(ok "$T/tsenv/node_modules/.bin/openapi-typescript" "$SPEC" -o "$D/ots/schema.ts")
  cp "$H/smoke/smoke_openapi_typescript.ts" "$D/ots/smoke.ts"
  ln -sfn "$T/tsenv/node_modules" "$D/ots/node_modules"
  echo '{"type":"module"}' > "$D/ots/package.json"
  cat > "$D/ots/tsconfig.json" <<'EOF2'
{ "compilerOptions": { "target": "es2022", "module": "nodenext", "moduleResolution": "nodenext",
  "lib": ["es2022", "dom"], "strict": true, "outDir": "dist", "types": ["node"] }, "files": ["smoke.ts", "schema.ts"] }
EOF2
  b=$(ok "$TSC" -p "$D/ots")
  for r in "${responses[@]}"; do smoke "$V" "$r" openapi-typescript typescript "$g" "$b" node "$D/ots/dist/smoke.js"; done

  # oapi-codegen, with the harness prep
  python3 -I "$H/oapi_codegen_prep.py" "$SPEC" "$D/openapi.oapi.json" >> "$LOG" 2>&1
  rm -rf "$D/out-oapi" && mkdir -p "$D/out-oapi"
  g=$(ok sh -c "cd '$D/out-oapi' && oapi-codegen -generate types,client -package ltapi -o ltapi.gen.go '$D/openapi.oapi.json'")
  b=$(ok sh -c "cd '$D/out-oapi' && go mod init github.com/livetennisapi/gen-oapi && go mod tidy && go build ./... && go vet ./...")
  rm -rf "$D/oapi-smoke" && mkdir -p "$D/oapi-smoke" && cp "$H/smoke/go-oapi-codegen/main.go" "$D/oapi-smoke/"
  if [ "$b" = pass ]; then
    b=$(ok sh -c "cd '$D/oapi-smoke' && go mod init smoke && go mod edit -require github.com/livetennisapi/gen-oapi@v0.0.0 \
        -replace github.com/livetennisapi/gen-oapi=../out-oapi && go mod tidy && go build -o smoke .")
  fi
  for r in "${responses[@]}"; do smoke "$V" "$r" oapi-codegen go "$g" "$b" "$D/oapi-smoke/smoke"; done
}

build_and_smoke S S base known unknown
build_and_smoke Snn Snn known unknown
build_and_smoke Splus Splus unknown
build_and_smoke Sopen Sopen unknown
# S again, with openapi-generator's enumUnknownDefaultCase. The other two generators have no such option.
OAG_EXTRA="--additional-properties=enumUnknownDefaultCase=true" OAG_ONLY=1 \
  build_and_smoke S-enumUnknownDefaultCase S base unknown
echo
cat "$CSV"
echo "results: $CSV, $TOOLCHAIN (log: $LOG)"
