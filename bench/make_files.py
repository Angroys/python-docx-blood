"""Makes the test documents with the original library."""
import docx,random,sys
random.seed(5)
W="lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore Zürich 東京 & <tag> naïve".split()
def words(n): return " ".join(random.choice(W) for _ in range(n))
def make(path,paras,tables,rows=20,cols=5):
    d=docx.Document()
    for i in range(paras):
        if i%25==0: d.add_heading(words(4),1+i%3)
        p=d.add_paragraph(words(12),style=None if i%7 else 'List Bullet')
        r=p.add_run(words(3)); r.bold=True
        p.add_run(words(5)).italic=bool(i%2)
        if i%10==0: p.add_run().add_break(); p.add_run("a\tb")
    for k in range(tables):
        t=d.add_table(rows,cols)
        for row in t.rows:
            for c in row.cells: c.text=words(3)
        t.cell(0,0).merge(t.cell(0,1))
        t.cell(1,0).merge(t.cell(2,0))
    d.save(path)
if __name__ == "__main__":
    make('small.docx',10,1,3,3); make('medium.docx',500,5); make('large.docx',10000,60)
