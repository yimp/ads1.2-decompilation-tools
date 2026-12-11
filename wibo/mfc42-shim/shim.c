/* Narrow compatibility experiment for ADS CLI, not a general MFC runtime. */
typedef unsigned int size_t;
__declspec(dllimport) void * __cdecl malloc(size_t);
__declspec(dllimport) void __cdecl free(void *);
__declspec(dllimport) int __cdecl printf(const char *, ...);
__declspec(dllimport) int __cdecl fflush(void *);
__declspec(dllimport) void __cdecl exit(int);
void __cdecl missing(unsigned n) { printf("[mfc-shim] unimplemented ordinal %u\n",n); fflush(0); exit(91); __builtin_trap(); }
typedef struct { int refs,len,cap; char data[1]; } StrData;
static StrData empty={-1,0,0,{0}};
typedef struct { char *p; } CString;
static unsigned n540,n800,n860,n1168,n1182,n342,n1253;
static void release(char *p){ if(p && p!=empty.data){StrData *d=(StrData *)(p-12); if(d->refs>0 && --d->refs==0) free(d);} }
CString *__thiscall f540(CString *s){++n540;s->p=empty.data;return s;}
void __thiscall f800(CString *s){++n800;release(s->p);s->p=empty.data;}
CString *__thiscall f860(CString *s,const char *p){unsigned n=0,i;StrData *d;++n860; if(p) while(p[n])n++; if(n){d=malloc(12+n+1);if(!d)missing(860);d->refs=1;d->len=d->cap=n;for(i=0;i<=n;i++)d->data[i]=p[i];}else d=&empty; release(s->p);s->p=d->data;return s;}
/* Fields used by ADS: class and factory list heads at 0x1c..0x2c. */
static unsigned char state[0x1200];
void * __stdcall f1168(void){++n1168;return state;}
typedef struct {int initialized; void *module,*resource,*classes,*factories;} Ext;
static void *linked[32];static Ext *owners[32];static unsigned used;
int __stdcall f1182(Ext *e,void *module){++n1182;if(!e->initialized){e->initialized=1;e->module=e->resource=module;e->classes=*(void **)(state+0x20);e->factories=*(void **)(state+0x2c);*(void **)(state+0x20)=*(void **)(state+0x1c);*(void **)(state+0x2c)=*(void **)(state+0x28);}return 1;}
void * __thiscall f342(void *self,Ext *e,int system){unsigned i;unsigned *p=self;++n342;if(used>=32)missing(342);for(i=0;i<16;i++)p[i]=0;p[8]=(unsigned)e->module;p[9]=(unsigned)e->resource;p[10]=(unsigned)e->classes;p[12]=(unsigned)e->factories;p[14]=system;linked[used]=self;owners[used++]=e;return self;}
void __stdcall f1253(Ext *e,int all){unsigned i=0;++n1253;while(i<used){if(all||owners[i]==e){free(linked[i]);--used;linked[i]=linked[used];owners[i]=owners[used];}else ++i;}e->initialized=0;
#ifdef SHIM_TRACE
 printf("[mfc-shim] 540=%u 800=%u 860=%u 1168=%u 1182=%u 342=%u 1253=%u\n",n540,n800,n860,n1168,n1182,n342,n1253);fflush(0);
#endif
}
