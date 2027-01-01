struct ScorePair {
    ScoreContainer primary,backup;
};
static_assert(sizeof(ScoreContainer)==0x2eb80 && __builtin_offsetof(ScorePair,backup)==0x2eb80);
extern "C" {
extern ScorePair *score_pair;
extern const char backup_score_name[],primary_score_name[];
}
__declspec(dllexport) unsigned __cdecl save_score_pair() {
    auto *score=score_pair;
    unsigned result=save_score_archive(backup_score_name,&score->backup);
    result|=save_score_archive(primary_score_name,&score->primary);
    std::memmove(score->backup.scores,score->primary.scores,sizeof(score->primary.scores));
    score->backup.record=score->primary.record;
    return result;
}
