import streamlit as st
import pandas as pd
import plotly.express as px
import json


st.set_page_config(layout='wide',page_title="Jal Jeevan App",page_icon="💧")


st.title('Jal Jeevan Mission – Assam Performance Dashboard (2024–2026)')

page = st.sidebar.radio(
    "Select Section",
    ["Village Saturation Analysis", "Infrastructure & HH Coverage"]
)

if page == "Village Saturation Analysis":


    st.markdown("""
    ### Rural Water Supply Monitoring Dashboard  
    **Jal Jeevan Mission – Assam (2024–2026)**  
    
    This dashboard provides dynamic monitoring of district-level saturation trends and performance snapshots.
    """)


    df=pd.read_csv('District Master 2024-2026')
    df.index += 1
    df.index.name = 'S.No'


    st.sidebar.title('Filters')

    selected_year = st.sidebar.selectbox('Select a Year',
                         ['All'] + sorted(df['Year'].unique()),
                         index=0)

    selected_district = st.sidebar.selectbox('Select a District',
                         ['All'] + sorted(df['District'].unique()),
                         index=0)

    filtered_df = df.copy()

    if selected_year != 'All':
        filtered_df = filtered_df[filtered_df['Year'] == selected_year]

    if selected_district != 'All':
        filtered_df = filtered_df[filtered_df['District'] == selected_district]

    st.dataframe(filtered_df)


    if selected_year == 'All' and selected_district == 'All':
        st.subheader('Assam State Performance Trend (2024-2026)')

        st.markdown("## 📈 State Level Multi-Year Performance Overview")
        st.caption("Trend of 100% FHTC villages and 0% villages across Assam")

        # Aggregate Yearly Data
        year_summary = df.groupby("Year").agg({
            "Nos. of Villages": "sum",
            "Nos. of Villages with (100% FHTC)": "sum",
            "Nos. of Villages with 0 FHTC": "sum"
        }).reset_index()

        year_summary["state_100_ratio"] = (
                                                  year_summary["Nos. of Villages with (100% FHTC)"] /
                                                  year_summary["Nos. of Villages"]
                                          ) * 100

        year_summary["state_0_ratio"] = (
                                                year_summary["Nos. of Villages with 0 FHTC"] /
                                                year_summary["Nos. of Villages"]
                                        ) * 100

        # Plot 100% Ratio Trend
        fig1 = px.line(
            year_summary,
            x="Year",
            y="state_100_ratio",
            markers=True,
            title="100% FHTC Coverage Trend"
        )

        fig1.update_layout(
            plot_bgcolor='rgba(255, 204, 153, 0.8)',
            paper_bgcolor='rgba(255, 230, 204, 0.5)'

        )
        # Optional: Add gridlines so the data doesn't "float" too much
        fig1.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig1.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        st.plotly_chart(fig1, use_container_width=True)



        # Plot 0% Ratio Trend
        fig2 = px.line(
            year_summary,
            x="Year",
            y="state_0_ratio",
            markers=True,
            title="0% FHTC Villages Trend"

        )

        fig2.update_layout(
            plot_bgcolor='rgba(255, 204, 153, 0.8)',
            paper_bgcolor='rgba(255, 230, 204, 0.5)'

        )
        # Optional: Add gridlines so the data doesn't "float" too much
        fig2.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig2.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        st.plotly_chart(fig2, use_container_width=True)

        latest_coverage = round(year_summary["state_100_ratio"].iloc[-1], 2)

        # with open("Assam.geojson") as f:
        #     geojson = json.load(f)
        #
        # fig = px.choropleth(
        #     df,
        #     geojson=geojson,
        #     featureidkey="properties.Dist_Name",
        #     locations="District",
        #     color="Nos. of Villages with (100% FHTC)",
        #     animation_frame="Year",
        #     color_continuous_scale="Blues",
        #     hover_name="District",
        #     title="Assam HH Coverage Progress (2024–2026)"
        # )
        #
        # fig.update_geos(fitbounds="locations", visible=False)
        #
        # st.plotly_chart(fig, use_container_width=True)

        st.info(f"""
        🔎 **Insight:**  
        As of {year_summary['Year'].max()}, Assam has achieved **{latest_coverage}% full village saturation**.  
        The upward trend indicates consistent improvement in rural water coverage.
        """)

    elif selected_district == "All" and selected_year != "All":

        # st.subheader(f"State Performance Snapshot – {selected_year}")

        # Filter year-specific data
        year_df = df[df["Year"] == selected_year]

        # ================= KPI CALC =================
        total_villages = year_df["Nos. of Villages"].sum()
        full_villages = year_df["Nos. of Villages with (100% FHTC)"].sum()
        zero_villages = year_df["Nos. of Villages with 0 FHTC"].sum()

        state_100_ratio = round((full_villages / total_villages) * 100, 2)
        state_0_ratio = round((zero_villages / total_villages) * 100, 2)

        # ================= KPI DISPLAY =================

        st.markdown(f"## 📊 State Snapshot – {selected_year}")
        st.caption("District comparison and risk monitoring")

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric("Total Villages", total_villages)
        col2.metric("100% Villages", full_villages)
        col3.metric("0% Villages", zero_villages)
        col4.metric("100% Coverage %", state_100_ratio)
        col5.metric("0% Coverage %", state_0_ratio)

        # ================= DISTRICT RATIO CALC =================
        year_df["district_100_ratio"] = (
            year_df["Nos. of Villages with (100% FHTC)"] /
            year_df["Nos. of Villages"]
        ) * 100

        # ================= RANKING CHART =================
        # st.subheader("District Ranking – 100% Coverage")
        st.markdown("### 🏆 District Coverage Ranking")

        ranking_df = year_df.sort_values("district_100_ratio", ascending=False)

        import plotly.express as px

        fig = px.bar(
            ranking_df,
            x="district_100_ratio",
            y="District",
            orientation="h",
            title="District Comparison",
        )

        fig.update_layout(yaxis={'categoryorder':'total ascending'})

        st.plotly_chart(fig, use_container_width=True)

        # ================= RISK DISTRICTS =================
        # st.subheader("Risk Districts ")
        st.markdown("### ⚠️ Risk Districts Monitoring (<50% Coverage)")

        risk_df = ranking_df[ranking_df["district_100_ratio"] < 50]

        if not risk_df.empty:
            st.dataframe(risk_df[["District", "district_100_ratio"]])
        else:
            st.success("No districts below 50% coverage 🎉")


    elif selected_district != "All" and selected_year == "All":

        # st.subheader(f"{selected_district} – 3 Year Performance Trend")
        st.markdown(f"## 📈 {selected_district} – Growth Analysis (2024–2026)")
        st.caption("Tracking multi-year improvement in saturation levels")


        district_df = df[df["District"] == selected_district].sort_values("Year")

        # Calculate Ratio
        district_df["district_100_ratio"] = (
            district_df["Nos. of Villages with (100% FHTC)"] /
            district_df["Nos. of Villages"]
        ) * 100

        district_df["district_0_ratio"] = (
            district_df["Nos. of Villages with 0 FHTC"] /
            district_df["Nos. of Villages"]
        ) * 100

        # ===== Latest Year Snapshot =====
        latest_row = district_df.iloc[-1]

        col1, col2, col3 = st.columns(3)

        col1.metric("Latest 100% Coverage %",
                    round(latest_row["district_100_ratio"],2))

        col2.metric("Latest 0% Villages %",
                    round(latest_row["district_0_ratio"],2))

        growth = district_df["district_100_ratio"].iloc[-1] - district_df["district_100_ratio"].iloc[0]

        col3.metric("3-Year Growth %",
                    round(growth,2))

        # ===== Trend Chart =====
        import plotly.express as px

        fig3 = px.line(
            district_df,
            x="Year",
            y="district_100_ratio",
            markers=True,
            title=f"{selected_district} – 100% Coverage Trend"
        )

        fig3.update_layout(
            plot_bgcolor='rgba(255, 204, 153, 0.8)',
            paper_bgcolor='rgba(255, 230, 204, 0.5)'

        )
        # Optional: Add gridlines so the data doesn't "float" too much
        fig3.update_xaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
        fig3.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')

        st.plotly_chart(fig3, use_container_width=True)

        if growth > 0:
            st.success(f"{selected_district} improved by {round(growth, 2)}% in 3 years.")
        else:
            st.warning("No growth observed in selected period.")


    else:

        # st.subheader(f"{selected_district} – Performance Snapshot ({selected_year})")
        st.markdown(f"## 📌 {selected_district} – Performance Snapshot ({selected_year})")
        st.caption("Detailed district-level saturation status")


        district_year_df = df[
            (df["District"] == selected_district) &
            (df["Year"] == selected_year)
        ]

        if not district_year_df.empty:

            row = district_year_df.iloc[0]

            total_villages = row["Nos. of Villages"]
            full_villages = row["Nos. of Villages with (100% FHTC)"]
            zero_villages = row["Nos. of Villages with 0 FHTC"]

            district_100_ratio = round((full_villages / total_villages) * 100, 2)
            district_0_ratio = round((zero_villages / total_villages) * 100, 2)

            col1, col2, col3, col4, col5 = st.columns(5)

            col1.metric("Total Villages", total_villages)
            col2.metric("100% Villages", full_villages)
            col3.metric("0% Villages", zero_villages)
            col4.metric("100% Coverage %", district_100_ratio)
            col5.metric("0% Coverage %", district_0_ratio)

            if district_100_ratio > 80:
                st.success("High performing district 🚀")
            elif district_100_ratio > 60:
                st.info("Moderate performance zone")
            else:
                st.error("Needs focused intervention")

        else:
            st.warning("No data available for this selection.")

elif page == "Infrastructure & HH Coverage":
    st.markdown("## 🚰 Infrastructure & Household Coverage Analysis")
    st.caption("Understanding relationship between PWS infrastructure and household tap coverage")

    infra_df = pd.read_csv("District wise PWS and FHTC Coverage.csv")

    st.dataframe(infra_df)

    selected_infra_district = st.selectbox(
        "Select District",
        ["All"] + sorted(infra_df["District Name"].unique())
    )

    if selected_infra_district == "All":
        col1, col2 = st.columns(2)

        col1.metric("Average HH Coverage %",
                    round(infra_df["coverage_percentage"].mean(), 2))

        col2.metric("Average PWS Coverage %",
                    round(infra_df["pws_coverage_%"].mean(), 2))

        import plotly.express as px

        fig = px.scatter(
            infra_df,
            x="pws_coverage_%",
            y="coverage_percentage",
            hover_name="District Name",
            title="PWS Infrastructure vs HH Coverage"
        )

        st.plotly_chart(fig, use_container_width=True)

        corr = round(
            infra_df["pws_coverage_%"].corr(
                infra_df["coverage_percentage"]
            ), 2)

        st.info(f"Correlation between PWS Coverage and HH Coverage: {corr}")

    else:

        row = infra_df[
            infra_df["District Name"] == selected_infra_district
            ].iloc[0]

        hh_percent = round(row["coverage_percentage"], 2)
        pws_percent = round(row["pws_coverage_%"], 2)

        col1, col2 = st.columns(2)

        col1.metric("HH Coverage %", hh_percent)
        col2.metric("PWS Coverage %", pws_percent)

        gap = round(pws_percent - hh_percent, 2)

        if gap > 5:
            st.warning("Infrastructure ahead — Household connection conversion lag.")
        elif gap < -5:
            st.error("Infrastructure bottleneck affecting coverage.")
        else:
            st.success("Balanced infrastructure and service delivery.")

    infra_df["Zone"] = infra_df.apply(
        lambda x: "High Infra - High Coverage"
        if x["pws_coverage_%"] > 80 and x["coverage_percentage"] > 80
        else "Infra Ahead"
        if x["pws_coverage_%"] > x["coverage_percentage"]
        else "Coverage Ahead"
        if x["coverage_percentage"] > x["pws_coverage_%"]
        else "Low Both",
        axis=1
    )

    fig4 = px.scatter(
        infra_df,
        x="pws_coverage_%",
        y="coverage_percentage",
        color="Zone",
        hover_name="District Name",
        size="total_households",  # optional bubble size
        title="Infrastructure vs Household Coverage — District Classification",
    )

    fig4.add_hline(y=80, line_dash="dash")
    fig4.add_vline(x=80, line_dash="dash")

    fig4.update_layout(
        xaxis_title="PWS Infrastructure Coverage %",
        yaxis_title="HH Tap Coverage %",
    )

    st.plotly_chart(fig4, use_container_width=True)

    with open("Assam.geojson") as f:
        geojson = json.load(f)

    fig = px.choropleth(
        infra_df,
        geojson=geojson,
        featureidkey="properties.Dist_Name",  # change if needed
        locations="District Name",
        color="Zone",
        hover_name="District Name",
        hover_data={
            "coverage_percentage": True,
            "pws_coverage_%": True,
            "Zone": True
        },
        title="Assam District Performance Classification",
    )

    fig.update_geos(fitbounds="locations", visible=False)

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 🔍 Key Observations")

    st.write("""
    - Overall HH Coverage improving year-on-year.
    - Certain districts consistently underperforming.
    - Infrastructure and service delivery gap visible in some regions.
    """)


st.markdown("""
<center>
Built using Streamlit | Data Source: Jal Jeevan Mission Reports  
</center>
""", unsafe_allow_html=True)