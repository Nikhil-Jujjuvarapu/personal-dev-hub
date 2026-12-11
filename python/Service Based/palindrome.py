def isPalindrome(s:str)->bool:
    l=0
    r=len(s)-1
    while l<r:
        if s[l].lower()!=s[r].lower():
            return False
        l+=1
        r-=1
    return True

print(isPalindrome("Madam"))

'''
Time Complexity - O(n)
Space Comlexity - O(1)
'''