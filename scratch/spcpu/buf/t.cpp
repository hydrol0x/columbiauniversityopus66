#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include "GL/glcorearb.h"
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <malloc.h>
static long rs(){FILE*f=fopen("/proc/self/statm","r");long a,b;if(fscanf(f,"%ld %ld",&a,&b)!=2)b=0;fclose(f);return b/256;}
#define F(T,N) static T N=(T)glfwGetProcAddress(#N)
int main(int c,char**v){int m=atoi(v[1]);glfwInit();glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR,4);glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR,1);glfwWindowHint(GLFW_OPENGL_PROFILE,GLFW_OPENGL_CORE_PROFILE);glfwWindowHint(GLFW_VISIBLE,0);auto*w=glfwCreateWindow(64,64,"",0,0);glfwMakeContextCurrent(w);
F(PFNGLGENBUFFERSPROC,glGenBuffers);F(PFNGLBINDBUFFERPROC,glBindBuffer);F(PFNGLBUFFERDATAPROC,glBufferData);F(PFNGLBUFFERSUBDATAPROC,glBufferSubData);F(PFNGLBUFFERSTORAGEPROC,glBufferStorage);F(PFNGLCOPYBUFFERSUBDATAPROC,glCopyBufferSubData);F(PFNGLFINISHPROC,glFinish);
size_t N=400u<<20;long r0=rs();{std::vector<char> d(N,5);long r1=rs();GLuint b;glGenBuffers(1,&b);glBindBuffer(GL_ARRAY_BUFFER,b);
if(m==0)glBufferData(GL_ARRAY_BUFFER,N,d.data(),GL_STATIC_DRAW);if(m==1)glBufferStorage(GL_ARRAY_BUFFER,N,d.data(),0);if(m==2){glBufferStorage(GL_ARRAY_BUFFER,N,0,GL_DYNAMIC_STORAGE_BIT);glBufferSubData(GL_ARRAY_BUFFER,0,N,d.data());}
if(m==3||m==4||m==5){if(m==3)glBufferData(GL_ARRAY_BUFFER,N,0,GL_STATIC_COPY);if(m==4)glBufferData(GL_ARRAY_BUFFER,N,0,GL_STATIC_DRAW);if(m==5)glBufferStorage(GL_ARRAY_BUFFER,N,0,0);GLuint s;glGenBuffers(1,&s);glBindBuffer(GL_COPY_READ_BUFFER,s);size_t P=8u<<20;for(size_t o=0;o<N;o+=P){glBufferData(GL_COPY_READ_BUFFER,P,d.data()+o,GL_STREAM_DRAW);glCopyBufferSubData(GL_COPY_READ_BUFFER,GL_ARRAY_BUFFER,0,o,P);}}
glFinish();printf("mode %d: base %ld, with data %ld, sent %ld,",m,r0,r1,rs());}
malloc_trim(0);glfwPollEvents();glfwSwapBuffers(w);printf(" own copy gone %ld\n",rs());}
