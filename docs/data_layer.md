# Data Layer

## SQLite

SQLite stores local app state and route-run history. The initial table is defined in `nodule_integral.storage`.

## DuckDB

DuckDB is reserved for analytical tables, cohort experiments, and pathway comparison outputs. It is an optional dependency.

## Parquet

Parquet is reserved for reproducible interchange between local analysis, registry-style exports, and downstream notebooks. It is an optional dependency through `pyarrow`.

The core router does not require DuckDB or Parquet.

