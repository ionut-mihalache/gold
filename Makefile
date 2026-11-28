antlr=java -jar antlr/antlr-4.13.0-complete.jar
antlr_options=-Dlanguage=Python3 -visitor -no-listener -Xexact-output-dir
grammars_dir=grammars
grammars_output_dir=$(grammars_dir)/gen/

ifeq ($(FILES),)
	FILES := $(shell ls descriptions/)
endif

.PHONY: build clean run check test

build:
	$(antlr) $(antlr_options) $(grammars_dir)/GOLDLexer.g4 -o $(grammars_output_dir)
	$(antlr) $(antlr_options) $(grammars_dir)/GOLDParser.g4 -lib $(grammars_output_dir) -o $(grammars_output_dir)

run:
	python3 gold.py $(FILES)

check:
	python3 gold.py --check $(FILES)

test:
	python3 -m unittest discover -s unit_tests -t . -v

clean:
	rm -rf $(grammars_output_dir)
