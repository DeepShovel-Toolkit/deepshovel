<template>
  <div id="container2" />
</template>
<script>
import * as G2 from "@antv/g2";
import { DataSet } from "@antv/data-set";
// const axios = require("axios");
export default {
  props: {
    year_freq: {
      type: Array,
      default: () => [],
    },
  },
  data() {
    return {
      mychart: null,
    };
  },
  watch: {
    year_freq() {
      this.$nextTick(() => {
        this.initChart();
      });
    },
  },
  mounted() {
    this.$nextTick(() => {
      const chartBox = document.getElementById("chart");
      this.svgSize = {
        width: chartBox.offsetWidth - 30,
        height: chartBox.offsetHeight - 18,
      };
      //   //   setTimeout(this.initNodes, 10)
      //   this.initNodes();
      this.initChart();
    });
  },
  methods: {
    resetData() {
      if (this.mychart) {
        this.mychart.destroy();
      }
      this.mychart = null;
    },
    initChart() {
      this.resetData();
      const { width, height } = this.svgSize;
      this.mychart = new G2.Chart({
        container: "container2",
        width,
        height,
        forceFit: true,
        padding: [1, 3, 10, 20],
      });
      if (this.year_freq.length < 4) {
        this.year_freq = [
          { year: this.year_freq[0]["year"] - 1, count: 0 },
        ].concat(this.year_freq);
        this.year_freq.push({
          year: this.year_freq[this.year_freq.length - 1]["year"] + 1,
          count: 0,
        });
      }

      var ds = new DataSet();
      var dv = ds.createView().source(this.year_freq);
      dv.transform({
        type: "regression",
        method: "logarithmic",
        fields: ["year", "count"],
        bandwidth: 1,
        as: ["Year", "Count"],
      });
      this.mychart.scale("count", {
        alias: "Papers",
      });
      this.mychart.scale("year", {
        type: "cat",
      });
      this.mychart.scale("Year", {
        type: "cat",
      });
      this.mychart.axis("year", {
        label: {
          textStyle: {
            fill: "#aaaaaa",
          },
        },
        tickLine: {
          alignWithLabel: false,
          length: 1,
        },
      });
      this.mychart.axis("count", {
        label: {
          textStyle: {
            fill: "#d9d9d9",
          },
        },
        title: {
          offset: 35,
        },
      });
      this.mychart.tooltip({
        share: true,
      });

      var view1 = this.mychart.view();
      view1.source(this.year_freq);
      view1.interval().position("year*count");

      var reg_res = [];
      var cnt_flag = 0;
      for (let i = 0; i < dv["rows"].length; i++) {
        if(dv["rows"][i]["Year"] === this.year_freq[cnt_flag]["year"]){
          cnt_flag += 1;
          reg_res.push(dv["rows"][i]);
        }
      }

      var view2 = this.mychart.view();
      view2.axis(false);
      view2.source(reg_res);
      view2
        .line()
        .position("Year*Count")
        .style({
          stroke: "#5b5dff",
          lineDash: [2, 2],
        });
      this.mychart.render();
    },
  },
};
</script>
<style lang="less" scoped></style>
