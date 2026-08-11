from streamlit.testing.v1 import AppTest

at = AppTest.from_file("app.py", default_timeout=60)
at.run()

if at.exception:
    for e in at.exception:
        print("EXCEPTION:", e)
else:
    print("No exceptions on initial run.")

print("Number of metrics:", len(at.metric))
for m in at.metric:
    print(" metric:", m.label, "=", m.value)

print("Number of plotly charts:", len(at.get("plotly_chart")))
print("Number of dataframes:", len(at.get("dataframe")))
print("Sidebar multiselect count:", len(at.sidebar.multiselect))
print("Sidebar slider count:", len(at.sidebar.slider))
