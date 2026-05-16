.PHONY: generate be fe validate

generate: be fe

be:
	@echo "[shared/contract] regenerate backend Pydantic models from openapi.yaml"
	@mkdir -p ../../backend/app/contract/generated
	@if command -v datamodel-codegen >/dev/null 2>&1; then \
		datamodel-codegen --input openapi.yaml --output ../../backend/app/contract/generated/models.py --input-file-type openapi --use-double-quotes; \
	else \
		echo "datamodel-codegen not installed; run \"cd backend && make install\" first."; \
		exit 1; \
	fi

fe:
	@echo "[shared/contract] regenerate frontend TS types + zod from openapi.yaml"
	@mkdir -p ../../frontend/src/contract/generated
	@cd ../../frontend && npx openapi-typescript ../shared/contract/openapi.yaml -o ./src/contract/generated/openapi.d.ts
	@cd ../../frontend && npx openapi-zod-client ../shared/contract/openapi.yaml -o ./src/contract/generated/client.ts

validate:
	@python3 -c "import yaml,sys; yaml.safe_load(open('openapi.yaml'))" && echo "openapi.yaml: valid YAML"
