IMAGE_NAME := log-parser-client
CONTAINER_NAME := log-parser-client
LOG_SERVICE_URL ?= http://localhost:5000
SAMPLE_LOGS_DIR := $(CURDIR)/sample_logs

.PHONY: build run clean

build:
	docker build -t $(IMAGE_NAME) .

run: build
	@docker rm -f $(CONTAINER_NAME) 2>/dev/null || true
	docker run -it --rm \
		--name $(CONTAINER_NAME) \
		-v "$(SAMPLE_LOGS_DIR):/shared-logs:ro" \
		-e LOG_DIRECTORY="/shared-logs" \
		-e LOG_SERVICE_URL="$(LOG_SERVICE_URL)" \
		$(IMAGE_NAME)

clean:
	@docker rm -f $(CONTAINER_NAME) 2>/dev/null || true
	@docker rmi $(IMAGE_NAME) 2>/dev/null || true

