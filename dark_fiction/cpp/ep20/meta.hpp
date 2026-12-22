#pragma once
struct CueDef { const char* key; float t; };
static const CueDef CUES[] = {{"L1",0.35f},{"L0",2.45f},{"L2",5.5f},{"L3",10.4f},{"L4",23.2f},{"L5",26.1f}};
static const int NCUES = 6;
static const float END = 31.2f, BLACK = 31.2f, FADE = 31.2f;
