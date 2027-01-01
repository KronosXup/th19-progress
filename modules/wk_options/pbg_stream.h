#pragma once
namespace Pbg {
class IFile {
public:
    virtual bool open(const char*,const char*)=0;
    virtual void close()=0;
    virtual unsigned read(void*,unsigned)=0;
    virtual bool write(const void*,unsigned)=0;
    virtual unsigned tell()=0;
    virtual unsigned size()=0;
    virtual bool seek(int,int)=0;
    virtual ~IFile() {}
};
class File : public IFile {
public:
    void *handle=reinterpret_cast<void*>(-1);
    unsigned access=0;
    bool open(const char*,const char*) override;
    void close() override;
    unsigned read(void*,unsigned) override;
    bool write(const void*,unsigned) override;
    unsigned tell() override;
    unsigned size() override;
    bool seek(int,int) override;
    ~File() override;
};
class MemFile : public IFile {
public:
    unsigned length=0;
    unsigned char *current=nullptr,*data=nullptr;
    bool open(const char*,const char*) override;
    void close() override;
    unsigned read(void*,unsigned) override;
    bool write(const void*,unsigned) override;
    unsigned tell() override;
    unsigned size() override;
    bool seek(int,int) override;
    ~MemFile() override;
};
class ResFile : public MemFile {
public:
    bool open(const char*,const char*) override;
    ~ResFile() override;
};

}
static_assert(sizeof(Pbg::IFile)==4 && sizeof(Pbg::File)==12 && sizeof(Pbg::MemFile)==16 && sizeof(Pbg::ResFile)==16);
