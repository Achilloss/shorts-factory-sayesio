#pragma once
struct CueDef { const char* key; float t; };
static const CueDef CUES[] = {{"L1",1.05f},{"L2",3.2f},{"L3",6.2f},{"L4",10.4f},{"L5",15.9f},{"L6",18.6f},{"L7",22.2f},{"L8",25.2f}};
static const int NCUES = 8;
static const float END = 33.6f, BLACK = 31.4f, FADE = 31.0f;
