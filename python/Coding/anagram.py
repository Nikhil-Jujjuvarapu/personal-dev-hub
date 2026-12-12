def is_anagram(a:str,b:str):
    a = a.replace(' ','').lower()
    b = b.replace(' ','').lower()
    if len(a)!=len(b):
        return False

    char_count = {}
    for i in a:
        if i not in char_count:
            char_count[i]=1
        else:
            char_count[i]+=1
    for i in b:
        if i not in char_count or char_count[i]==0:
            return False
        char_count[i]-=1
    return True

print(is_anagram("Dormitory", "Dirty room"))