# Magento Configuration Explorer

A Python command-line tool that lists Magento admin configuration fields from module XML. It gives developers and QA a searchable CSV reference for finding configuration paths, declared scopes, and same-module defaults.

## Run the example

Requires Python 3.10 or later. No dependencies to install.

```sh
python3 explorer.py examples --search sync
```

The sample lists `example_catalog/import/enabled` with the scopes `default,website` and a default value of `0`. Its group hides the field at store-view scope.

## Scan your modules

```sh
python3 explorer.py /path/to/magento/app/code > configuration.csv
```

Pass any module directory or a parent directory such as `vendor/magento`. Use `--search` to filter by configuration path or field label.

The CSV represents declarations found on disk. Each row identifies its source XML, so declarations from different modules can appear separately. Scope reporting uses visibility flags on the field and its ancestors within that file. The tool does not resolve Magento's cross-module XML merge, includes, database values, environment overrides, or effective storefront settings. A blank default means the module has no scalar default for the path or declares an empty value.

The example module contains synthetic XML for demonstrating the parser.
