# Source the framework without installing it.
# Usage: source("/path/to/invpar/load.R")  (sets the invpar home from this file's location)
local({
  args <- commandArgs(trailingOnly = FALSE)
  f <- sub("^--file=", "", args[grepl("^--file=", args)])
  home <- if (exists("INVPAR_HOME", envir = globalenv())) get("INVPAR_HOME", envir = globalenv()) else
    "/home/aaron/jobs/param_registry_20261211/trackC/invpar"
  assign("INVPAR_HOME", home, envir = globalenv())
  for (fn in sort(list.files(file.path(home, "R"), pattern = "\\.R$", full.names = TRUE))) {
    sys.source(fn, envir = globalenv())
  }
})
