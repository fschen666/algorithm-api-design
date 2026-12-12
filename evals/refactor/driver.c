/* Wrap the unchanged old caller so the same object can be linked twice. */
int check_retry(void);

int main(void)
{
    return check_retry();
}
