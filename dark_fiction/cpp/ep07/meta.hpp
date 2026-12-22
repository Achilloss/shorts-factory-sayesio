#pragma once
struct CueDef { const char* key; float t; };
static const CueDef CUES[] = {{"L1",1.05f},{"L2",2.6f},{"L3",3.6f},{"L4",10.6f},{"L5",17.9f},{"L6",25.95f},{"L7",27.3f},{"L8",30.8f}};
static const int NCUES = 8;
static const float END = 42.0f, BLACK = 40.2f, FADE = 39.9f;
