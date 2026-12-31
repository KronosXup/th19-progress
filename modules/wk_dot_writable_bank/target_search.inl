
inline FrameLinkT<SpawnContext>* LiveActors::first_scan(){
 if(cursors[level]){++level;if(level>=4)level=3;}
 auto *n=head.next;if(n)cursors[level]=n->next;else cursors[level]=nullptr;return n;
}
inline FrameLinkT<SpawnContext>* LiveActors::advance_scan(){
 auto *n=cursors[level];if(n)cursors[level]=n->next;return n;
}
inline void LiveActors::finish_scan(){cursors[level]=nullptr; if(level>0)--level;}
SpawnContext *ArrivalManager::lookup(unsigned id){
 if(!id)return nullptr;
 for(auto *n=enemies.first_scan();n;n=enemies.advance_scan())if(n->item->enemy.id==id){enemies.finish_scan();return n->item;}
 enemies.finish_scan();return nullptr;
}
