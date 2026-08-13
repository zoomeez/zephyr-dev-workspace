PROJECT_NAME ?= zephyr-dev-workspace
BOARD ?= xiao_esp32c3/esp32c3
APP_DIR ?= app
BUILD_ROOT ?= /workspaces/.build
BUILD_DIR ?= $(BUILD_ROOT)/$(PROJECT_NAME)-$(subst /,_,$(BOARD))

.PHONY: build pristine run probe flash

build:
	west build -p auto -b "$(BOARD)" -s "$(APP_DIR)" -d "$(BUILD_DIR)"

pristine:
	west build -p always -b "$(BOARD)" -s "$(APP_DIR)" -d "$(BUILD_DIR)"

run: build
	west build -d "$(BUILD_DIR)" -t run

probe:
	zephyr-runner-client probe --runner esp32

flash: build
	zephyr-runner-client flash \
		--build-dir "$(BUILD_DIR)" \
		--option after=watchdog-reset
