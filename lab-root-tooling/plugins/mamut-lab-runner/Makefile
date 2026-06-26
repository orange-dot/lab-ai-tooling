.PHONY: build
build:
	cd cmd/mamut-codex-phase && \
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 \
	go build -trimpath -ldflags '-s -w' -o ../../bin/mamut-codex-phase
	cd cmd/oss-contrib-phase && \
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 \
	go build -trimpath -ldflags '-s -w' -o ../../bin/oss-contrib-phase
	cd cmd/mamut-coop-step && \
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 \
	go build -trimpath -ldflags '-s -w' -o ../../bin/mamut-coop-step
	cd cmd/mamut-temporal-gateway && \
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 \
	go build -trimpath -ldflags '-s -w' -o ../../bin/mamut-temporal-gateway
	cd cmd/lint-mamut-workflow && \
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 \
	go build -trimpath -ldflags '-s -w' -o ../../bin/lint-mamut-workflow

.PHONY: coop
coop:
	cd ../../workspace/platform/cooperations && \
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 \
	go build -trimpath -ldflags '-s -w' -o coop ./cmd/coop

.PHONY: test
test:
	go test ./...

.PHONY: smoke-temporal-gateway
smoke-temporal-gateway:
	bash scripts/temporal-gateway-smoke.sh
