def is_plaindrome(s:str)->bool:
    l,r = 0,len(s)-1
    while l<r:
        print(l,r)
        while l<r and not s[l].isalpha():
            l+=1
            print(l,r)
        while l<r and not s[r].isalpha():
            r-=1
            print(l,r)
        if s[l].lower()!=s[r].lower():
            return False
        l+=1
        r-=1
    return True

print(is_plaindrome("A man, a plan, a canal: Panama"))