test:
	pytest

build:
	sam build

deploy:
	sam deploy --guided

delete:
	sam delete
