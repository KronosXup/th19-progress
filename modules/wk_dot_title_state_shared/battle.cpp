#include "ability-parser.inl"

// The title-table parser shares the existing bounded text-copy service.
#include "title_scan.inl"
#include "text_parser.inl"

// Title mode state and the existing title text readers both belong to the
// actual title controller's state/record processing path.
#include "clock.h"
struct Task;
#include "title-state.inl"
